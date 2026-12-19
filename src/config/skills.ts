import LESSONS from '../../backend/data/lessons.json'
const labels = Object.fromEntries(LESSONS.map(l=>[l.id,l.title]))
export const skillName = (id:string) => labels[id] ?? id.split('-').join(' ')
