"""Business rules and queries. The API routes and the importer both go through here."""

import re
import unicodedata
import uuid
from collections.abc import Sequence
from typing import Any, Optional, TypeVar

from sqlalchemy import ColumnElement, func, or_, select
from sqlalchemy.orm import Session

from .models import (
    CLOSING_EVENTS,
    Base,
    Company,
    CompanyRecruiter,
    CompanyStatus,
    CompanyType,
    Event,
    EventType,
)
from .schemas import CompanyIn, CompanyPatch, EventIn, EventPatch


class DomainError(Exception):
    """A refusal that maps to an HTTP status and a message the UI can show."""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


def slugify(text: str) -> str:
    """Same rule as public/js/dom-utils.js: lowercase, no accents, dashes between
    words."""
    text = unicodedata.normalize("NFD", text.lower().strip())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"(^-|-$)", "", re.sub(r"[^a-z0-9]+", "-", text))


_Model = TypeVar("_Model", bound=Base)


def _unique_id(session: Session, model: type[Base], base: str) -> str:
    candidate, n = base, 2
    while session.get(model, candidate) is not None:
        candidate = "%s-%d" % (base, n)
        n += 1
    return candidate


def check_id(value: str | None) -> str:
    if not value or "/" in value or len(value) > 200:
        raise DomainError(400, "Invalid id")
    return value


def _get(session: Session, model: type[_Model], record_id: str, label: str) -> _Model:
    record = session.get(model, record_id)
    if record is None:
        raise DomainError(404, "%s not found" % label)
    return record


def name_owner(session: Session, name: str):
    """The id of the company that already has this name (the column compares ignoring
    case)."""
    return session.scalar(select(Company.id).where(Company.name == name))


def find_company(session: Session, name: str):
    """The company with this name (ignoring case), or whose id is its slug, like the
    front end finds it."""
    owner = name_owner(session, name.strip()) or slugify(name)
    return session.get(Company, owner) if owner else None


# ---------- Companies ----------


def _involving(company_id: str) -> ColumnElement[bool]:
    """The events a company is in: its own, and those of the clients that came through
    it."""
    return or_(Event.company_id == company_id, Event.via_company_id == company_id)


# not an event type: what an archive by hand is called, since it closes a process nobody
# ended
GHOSTED = "ghosted"


def company_closed_by(events: Sequence[Any]) -> Optional[str]:
    """How the process of a company was closed, or None while it is open. The latest
    event is the one on the latest day; a closing event wins a tie on the day whatever
    its time, and among the rest the later time wins. When the latest event closes the
    process, its type is the answer (rejection, red_flag, on_hold, offer), except the
    archive the user does by hand: the company just stopped answering, so it is
    ghosted."""
    if not events:
        return None
    closing = {e.value for e in CLOSING_EVENTS}
    latest = max(events, key=lambda e: (e.date, e.type in closing, e.time or "00:00"))
    if latest.type not in closing:
        return None
    return GHOSTED if latest.type == EventType.archive.value else latest.type


def company_status(events: Sequence[Any]) -> CompanyStatus:
    """Archived when the latest event closes the process, active otherwise (and with no
    events)."""
    return CompanyStatus.archived if company_closed_by(events) else CompanyStatus.active


def list_companies(session: Session, company_type: str | None = None) -> list[Company]:
    query = select(Company).order_by(Company.name)
    if company_type is not None:
        query = query.where(Company.company_type == company_type)
    companies = list(session.scalars(query))
    events: dict[str, list[Any]] = {}
    for event in session.execute(
        select(
            Event.company_id, Event.via_company_id, Event.date, Event.time, Event.type
        )
    ):
        for company_id in {event.company_id, event.via_company_id} - {None}:
            events.setdefault(company_id, []).append(event)
    for company in companies:
        company.status = company_status(events.get(company.id, [])).value
        company.closed_by = company_closed_by(events.get(company.id, []))
    return companies


def get_company(session: Session, company_id: str) -> Company:
    company = _get(session, Company, company_id, "Company")
    events = list(session.scalars(select(Event).where(_involving(company_id))).unique())
    company.status = company_status(events).value
    company.closed_by = company_closed_by(events)
    return company


def set_recruiters(session: Session, company: Company, urls: list[str]):
    company.recruiters.clear()
    # the old rows go first, or the new ones would clash on (company, position)
    session.flush()
    company.recruiters.extend(
        CompanyRecruiter(position=i, url=url) for i, url in enumerate(urls)
    )


def check_via(
    session: Session,
    company_type: str,
    via_company_id: str | None,
    own_id: str | None = None,
) -> None:
    """Only a client has a via, and it is an agency (not the company itself)."""
    if via_company_id is None:
        return
    if company_type != CompanyType.client.value:
        raise DomainError(
            422,
            "Only a client can come through an agency: viaCompanyId is for a client",
        )
    via = session.get(Company, via_company_id)
    if via is None:
        raise DomainError(422, 'viaCompanyId "%s" does not exist' % via_company_id)
    if via.company_type != CompanyType.agency.value or via_company_id == own_id:
        raise DomainError(422, 'viaCompanyId "%s" is not an agency' % via_company_id)


def company_fields(data: CompanyIn) -> dict[str, Any]:
    fields = data.model_dump(exclude={"recruiters"})
    fields["company_type"] = (
        fields["company_type"].value
        if hasattr(fields["company_type"], "value")
        else fields["company_type"]
    )
    return fields


def create_company(session: Session, data: CompanyIn) -> Company:
    if name_owner(session, data.name):
        raise DomainError(409, 'A company named "%s" already exists' % data.name)
    slug = slugify(data.name)
    if not slug:
        raise DomainError(422, "The name needs at least one letter or digit")
    fields = company_fields(data)
    check_via(session, fields["company_type"], fields["via_company_id"])
    company = Company(id=_unique_id(session, Company, slug), **fields)
    session.add(company)
    session.flush()
    set_recruiters(session, company, data.recruiters)
    session.commit()
    return get_company(session, company.id)


def _still_an_agency_of(session: Session, company_id: str):
    """Why a company can't stop being an agency: it is the agency of clients or
    events."""
    clients = session.scalar(
        select(func.count())
        .select_from(Company)
        .where(Company.via_company_id == company_id)
    )
    events = session.scalar(
        select(func.count())
        .select_from(Event)
        .where(Event.via_company_id == company_id)
    )
    if clients or events:
        raise DomainError(
            409,
            "It is the agency of %d client%s and %d event%s: they have to change first"
            % (
                clients,
                "" if clients == 1 else "s",
                events,
                "" if events == 1 else "s",
            ),
        )


def _still_a_client_through_an_agency(session: Session, company_id: str):
    """Why a client can't become an agency: some of its events came through an agency,
    and an agency's events have no via. Refused rather than dropped, so the record of
    who brought the process is never lost."""
    events = session.scalar(
        select(func.count())
        .select_from(Event)
        .where(Event.company_id == company_id, Event.via_company_id.is_not(None))
    )
    if events:
        raise DomainError(
            409,
            "It has %d event%s that came through an agency: they have to change first"
            % (events, "" if events == 1 else "s"),
        )


def update_company(session: Session, company_id: str, patch: CompanyPatch) -> Company:
    company = _get(session, Company, company_id, "Company")
    changes = patch.model_dump(exclude_unset=True)
    recruiters = changes.pop("recruiters", None)
    if "company_type" in changes and changes["company_type"] is not None:
        changes["company_type"] = changes["company_type"].value
    for key in ("name", "notes", "company_type"):  # these columns can't be NULL
        if key in changes and changes[key] is None:
            raise DomainError(422, '"%s" cannot be empty' % key)
    owner = name_owner(session, changes["name"]) if "name" in changes else None
    if owner and owner != company_id:
        raise DomainError(
            409, 'Another company is already named "%s"' % changes["name"]
        )
    new_type = changes.get("company_type", company.company_type)
    if (
        new_type == CompanyType.client.value
        and company.company_type == CompanyType.agency.value
    ):
        _still_an_agency_of(session, company_id)
    if (
        new_type == CompanyType.agency.value
        and company.company_type == CompanyType.client.value
    ):
        _still_a_client_through_an_agency(session, company_id)
    if new_type == CompanyType.agency.value and "via_company_id" not in changes:
        changes["via_company_id"] = None  # an agency has none: becoming one drops it
    check_via(
        session,
        new_type,
        changes.get("via_company_id", company.via_company_id),
        company_id,
    )
    for key, value in changes.items():
        setattr(company, key, value)
    if recruiters is not None:
        set_recruiters(session, company, recruiters)
    session.commit()
    return get_company(session, company_id)


def replace_company(session: Session, company_id: str, data: CompanyIn) -> Company:
    """PUT: the record becomes exactly what was sent (and is created if it didn't
    exist)."""
    check_id(company_id)
    owner = name_owner(session, data.name)
    if owner and owner != company_id:
        raise DomainError(409, 'Another company is already named "%s"' % data.name)
    fields = company_fields(data)
    company = session.get(Company, company_id)
    if (
        company is not None
        and company.company_type == CompanyType.agency.value
        and fields["company_type"] == CompanyType.client.value
    ):
        _still_an_agency_of(session, company_id)
    if (
        company is not None
        and company.company_type == CompanyType.client.value
        and fields["company_type"] == CompanyType.agency.value
    ):
        _still_a_client_through_an_agency(session, company_id)
    check_via(session, fields["company_type"], fields["via_company_id"], company_id)
    if company is None:
        company = Company(id=company_id)
        session.add(company)
    for key, value in fields.items():
        setattr(company, key, value)
    session.flush()
    set_recruiters(session, company, data.recruiters)
    session.commit()
    return get_company(session, company_id)


def delete_company(session: Session, company_id: str):
    company = _get(session, Company, company_id, "Company")
    count = session.scalar(
        select(func.count()).select_from(Event).where(_involving(company_id))
    )
    if count:
        raise DomainError(
            409,
            "This company still has %d event%s. Delete or move them first."
            % (count, "" if count == 1 else "s"),
        )
    session.delete(company)  # its recruiters go with it, and its clients become direct
    session.commit()


# ---------- Events ----------


def list_events(
    session: Session,
    *,
    jd_url: str | None = None,
    company_id: str | None = None,
    event: str | None = None,
) -> list[Event]:
    query = select(Event)
    for column, value in ((Event.jd_url, jd_url), (Event.type, event)):
        if value is not None:
            query = query.where(column == value)
    if company_id is not None:
        query = query.where(_involving(company_id))
    query = query.order_by(
        Event.date.desc(),
        func.coalesce(Event.time, "").desc(),
        Event.created_at.desc(),
        Event.id,
    )
    return list(session.scalars(query).unique())


def get_event(session: Session, event_id: str) -> Event:
    return _get(session, Event, event_id, "Event")


def _check_event_companies(
    session: Session, company_id: str | None, via_company_id: str | None
) -> None:
    """What an event points to exists; a via is an agency, and only a client's event has
    one."""
    company = None
    if company_id is not None:
        company = session.get(Company, company_id)
        if company is None:
            raise DomainError(422, 'companyId "%s" does not exist' % company_id)
    if via_company_id is not None:
        via = session.get(Company, via_company_id)
        if via is None:
            raise DomainError(422, 'viaCompanyId "%s" does not exist' % via_company_id)
        if via.company_type != CompanyType.agency.value:
            raise DomainError(
                422, 'viaCompanyId "%s" is not an agency' % via_company_id
            )
        if company is None or company.company_type != CompanyType.client.value:
            raise DomainError(
                422,
                (
                    "Only an event of a client has a viaCompanyId: the company has "
                    "to be a client"
                ),
            )


def _event_columns(fields: dict[str, Any]) -> dict[str, Any]:
    """API field names -> columns. What the event points to is checked by the caller,
    with the values the event ends up with: a PATCH sends only what changes, so its
    fields alone are not the pair to check."""
    columns: dict[str, Any] = {}
    for key, value in fields.items():
        columns["type" if key == "event" else key] = (
            value.value if hasattr(value, "value") else value
        )
    return columns


def checked_event_columns(session: Session, data: EventIn) -> dict[str, Any]:
    """The columns of a whole event (a create or a replace), with what it points to
    checked."""
    columns = _event_columns(data.model_dump())
    _check_event_companies(
        session, columns.get("company_id"), columns.get("via_company_id")
    )
    return columns


def _insert_event(session: Session, event_id: str, columns: dict[str, Any]) -> Event:
    event = Event(id=event_id, **columns)
    session.add(event)
    session.flush()
    return event


def create_event(session: Session, data: EventIn) -> Event:
    event = _insert_event(
        session, uuid.uuid4().hex[:20], checked_event_columns(session, data)
    )
    session.commit()
    return event


def _check_passive_message(event_type: str | None, company_id: str | None) -> None:
    if event_type == EventType.passive_message.value and not company_id:
        raise DomainError(
            422,
            "A passive message needs a company: say which one the recruiter works for",
        )


def update_event(session: Session, event_id: str, patch: EventPatch) -> Event:
    event = get_event(session, event_id)
    columns = _event_columns(patch.model_dump(exclude_unset=True))
    for key in ("date", "type"):
        if key in columns and columns[key] is None:
            raise DomainError(
                422, '"%s" cannot be empty' % ("event" if key == "type" else key)
            )
    if "notes" in columns and columns["notes"] is None:
        columns["notes"] = ""
    company_id = columns["company_id"] if "company_id" in columns else event.company_id
    via_company_id = (
        columns["via_company_id"]
        if "via_company_id" in columns
        else event.via_company_id
    )
    if via_company_id is not None and "via_company_id" not in columns:
        # The agency the event already had goes when its company is no longer a client
        # (none, or an agency); one the patch sends is checked as it is.
        company = session.get(Company, company_id) if company_id is not None else None
        if company is None or company.company_type != CompanyType.client.value:
            via_company_id = columns["via_company_id"] = None
    _check_event_companies(session, company_id, via_company_id)
    _check_passive_message(columns.get("type", event.type), company_id)
    for key, value in columns.items():
        setattr(event, key, value)
    session.commit()
    return event


def replace_event(session: Session, event_id: str, data: EventIn) -> Event:
    check_id(event_id)
    columns = checked_event_columns(session, data)
    event = session.get(Event, event_id)
    if event is None:
        event = _insert_event(session, event_id, columns)
    else:
        for key, value in columns.items():
            setattr(event, key, value)
    session.commit()
    return event


def delete_event(session: Session, event_id: str):
    session.delete(get_event(session, event_id))
    session.commit()
