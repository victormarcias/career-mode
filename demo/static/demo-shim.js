// The static demo's server: GitHub Pages serves files only, so this script answers the app's requests from the
// files build_static.py saved (demo-data/), in the browser. It runs before the app and changes nothing in it.
//
// - Read-only: any request to the API but a GET is refused, as the server of the demo would.
// - The events were made for one fixed day (referenceDay); every date is moved by the days from that day to
//   today, so the calendar always shows the last two weeks and the coming days.
// - The live feed (api/stream) never fires: nothing changes.
;(() => {
  const realFetch = window.fetch.bind(window)
  const base = new URL('.', document.baseURI)
  const DAY = 86400000
  let data = null

  const json = (body, status = 200) =>
    new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })

  function localToday() {
    const now = new Date()
    return Date.UTC(now.getFullYear(), now.getMonth(), now.getDate())
  }

  function shiftDate(iso, days) {
    const [y, m, d] = iso.split('-').map(Number)
    return new Date(Date.UTC(y, m - 1, d) + days * DAY).toISOString().slice(0, 10)
  }

  async function load() {
    if (data) return data
    const raw = await realFetch(new URL('demo-data/data.json', base)).then((r) => r.json())
    const days = Math.round((localToday() - Date.parse(raw.referenceDay)) / DAY)
    raw.events = raw.events.map((e) => ({ ...e, date: shiftDate(e.date, days) }))
    data = raw
    return data
  }

  async function file(name, type) {
    const response = await realFetch(new URL('demo-data/' + name, base))
    return new Response(await response.blob(), {
      status: response.status,
      headers: { 'Content-Type': type, 'X-Profile-Example': 'false' },
    })
  }

  async function answerApi(path, params) {
    const d = await load()
    const notFound = json({ detail: 'Not found' }, 404)
    if (path === 'api/events') {
      return json(
        d.events.filter(
          (e) =>
            (!params.has('jdUrl') || e.jdUrl === params.get('jdUrl')) &&
            (!params.has('event') || e.event === params.get('event')) &&
            (!params.has('companyId') ||
              e.companyId === params.get('companyId') ||
              e.viaCompanyId === params.get('companyId')),
        ),
      )
    }
    if (path === 'api/companies') {
      return json(d.companies.filter((c) => !params.has('companyType') || c.companyType === params.get('companyType')))
    }
    let m = path.match(/^api\/(events|companies)\/([^/]+)$/)
    if (m) {
      const row = d[m[1]].find((r) => r.id === decodeURIComponent(m[2]))
      return row ? json(row) : notFound
    }
    if (path === 'api/settings/env') return json(d.env)
    if (path === 'api/settings/photo') return json(d.photo)
    if (path === 'api/version') return json(d.version)
    return notFound
  }

  window.fetch = async (input, init = {}) => {
    const url = new URL(typeof input === 'string' || input instanceof URL ? input : input.url, document.baseURI)
    const method = (init.method || (input instanceof Request ? input.method : 'GET')).toUpperCase()
    if (url.origin !== base.origin || !url.pathname.startsWith(base.pathname)) return realFetch(input, init)
    const path = url.pathname.slice(base.pathname.length)
    if (path === 'outreach.md' || path === 'profile.md') return file(path, 'text/markdown; charset=utf-8')
    if (!path.startsWith('api/')) return realFetch(input, init)
    if (!['GET', 'HEAD'].includes(method)) return json({ detail: 'This is a read-only demo.' }, 403)
    return answerApi(path, url.searchParams)
  }

  window.EventSource = class {
    constructor(url) {
      this.url = url
      this.readyState = 1
      this.onopen = this.onmessage = this.onerror = null
    }
    addEventListener() {}
    removeEventListener() {}
    close() {
      this.readyState = 2
    }
  }
})()
