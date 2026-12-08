import { signed } from '../format'

interface Props {
  bss: number
  ciLow: number
  ciHigh: number
  /** Half-width of the axis; zero sits in the middle. */
  extent: number
}

export function BssBar({ bss, ciLow, ciHigh, extent }: Props) {
  const toPct = (v: number) => `${50 + (Math.max(-extent, Math.min(extent, v)) / extent) * 50}%`
  const left = toPct(ciLow)
  const right = toPct(ciHigh)
  const label = `BSS ${signed(bss)}, interval ${signed(ciLow)} to ${signed(ciHigh)}`
  return (
    <span className="bssbar" role="img" aria-label={label}>
      <span className="bssbar-zero" />
      <span className="bssbar-range" style={{ left, width: `calc(${right} - ${left})` }} />
      <span className="bssbar-point" style={{ left: toPct(bss) }} />
    </span>
  )
}
