import { useAccount } from '@/context/AccountContext'

export function ParticipantConnection() {
  const {account} = useAccount()
  if (!account?.participant) return null
  return <p className="rounded-xl border border-line bg-white p-4 text-xs leading-6 text-charcoal-muted">You are connected with an individually issued research credential. Your existing participant records are preserved. To change participant, sign out first. Contact your study administrator if your token needs to be replaced.</p>
}
