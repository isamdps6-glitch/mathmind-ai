import { Fragment } from 'react'

/** Safe text and semantic superscripts. No HTML injection or expression evaluation. */
export function MathText({ children }: { children: string }) {
  return <span className="math-text">{children.split(/(\^(?:\([^()]+\)|[−-]?(?:\d+|[a-z])))/g).map((part, i) =>
    /^\^(?:\([^()]+\)|[−-]?(?:\d+|[a-z]))$/.test(part) ? <sup key={i}>{part.slice(1).replace(/^\((.*)\)$/, '$1')}</sup> : <Fragment key={i}>{part}</Fragment>,
  )}</span>
}
