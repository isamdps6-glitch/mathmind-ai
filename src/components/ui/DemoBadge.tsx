import { DataBadge } from './DataBadge'

/**
 * Backwards-compatible alias. Prefer importing {@link DataBadge} directly and
 * choosing the `demo` or `live` variant explicitly.
 */
export function DemoBadge({ className }: { className?: string }) {
  return <DataBadge variant="demo" className={className} />
}
