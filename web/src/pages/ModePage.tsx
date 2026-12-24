import { useEffect, useMemo, useState } from 'react'
import { getMonthlyByMode, type MonthlyPoint } from '../api'
import MonthlyChart from '../components/MonthlyChart'
import MonthlyStackedByYear from '../components/MonthlyStackedByYear'
import TopStations from '../components/TopStations'
import CauseChart from '../components/CauseChart'
import PeakHourChart from '../components/PeakHourChart'

type Mode = 'all' | 'subway' | 'streetcar' | 'bus'
type Period = { fromDate: string; toDate: string; year: number }

// The published files end months before today, so the default period ends with
// the last month in the data: its final day, and the 90 days before that.
function defaultPeriod(months: MonthlyPoint[], mode: Mode): Period {
  const last = months.filter(p => mode === 'all' || p.source === mode).map(p => p.month).sort().pop()
  const [y, m] = last ? last.split('-').map(Number) : []
  const end = y && m ? new Date(Date.UTC(y, m, 0)) : new Date()
  const start = new Date(end)
  start.setUTCDate(start.getUTCDate() - 90)
  return { fromDate: start.toISOString().slice(0, 10), toDate: end.toISOString().slice(0, 10), year: end.getUTCFullYear() }
}

export default function ModePage({ mode }: { mode: Mode }) {
  const [months, setMonths] = useState<MonthlyPoint[] | null>(null)
  const [picked, setPicked] = useState<Partial<Period>>({})

  useEffect(() => {
    getMonthlyByMode().then(setMonths).catch(() => setMonths([]))
  }, [])

  const defaults = useMemo(() => defaultPeriod(months ?? [], mode), [months, mode])
  const year = picked.year ?? defaults.year

  const header = useMemo(() => {
    if (mode === 'all') return 'All Modes'
    return mode[0].toUpperCase() + mode.slice(1)
  }, [mode])

  return (
    <div>
      <h1 style={{ marginBottom: 8 }}>{header}</h1>
      <section>
        <h2 style={{ fontSize: 18 }}>Monthly Events (stacked by year)</h2>
        <MonthlyStackedByYear sourceFilter={mode === 'all' ? undefined : (mode as any)} />
      </section>

      {mode !== 'all' && months && (
        <>
          <section style={{ marginTop: 24 }}>
            <h2 style={{ fontSize: 18 }}>Top Stations</h2>
            <div style={{ display: 'flex', gap: 12, alignItems: 'center', flexWrap: 'wrap', marginBottom: 12 }}>
              <label>
                From:
                <input type="date" value={picked.fromDate ?? defaults.fromDate} onChange={e => setPicked(p => ({ ...p, fromDate: e.target.value }))} style={{ marginLeft: 8 }} />
              </label>
              <label>
                To:
                <input type="date" value={picked.toDate ?? defaults.toDate} onChange={e => setPicked(p => ({ ...p, toDate: e.target.value }))} style={{ marginLeft: 8 }} />
              </label>
            </div>
            <TopStations source={mode as any} fromDate={picked.fromDate || defaults.fromDate} toDate={picked.toDate || defaults.toDate} />
          </section>

          <section style={{ marginTop: 24 }}>
            <h2 style={{ fontSize: 18 }}>Top Causes</h2>
            <div style={{ display: 'flex', gap: 12, alignItems: 'center', marginBottom: 12 }}>
              <label>
                Year:
                <input type="number" min={2014} max={2100} value={year} onChange={e => setPicked(p => ({ ...p, year: parseInt(e.target.value, 10) || undefined }))} style={{ marginLeft: 8, width: 100 }} />
              </label>
            </div>
            <CauseChart source={mode as any} year={year} />
          </section>

          <section style={{ marginTop: 24, marginBottom: 32 }}>
            <h2 style={{ fontSize: 18 }}>Events by Hour</h2>
            <PeakHourChart source={mode as any} year={year} />
          </section>
        </>
      )}
    </div>
  )
}
