// A bound input is not a positive citation when the required fields are absent.
export function unobservedSources(report) {
  const cited = new Set([
    ...(report.criteria || []).flatMap(row => row.observations || []),
    ...(report.subjects || []).flatMap(row => row.evidence || []),
  ].map(item => item.evidence_id));
  const ids = new Set(report.evidence_ids || []);
  const bound = (report.source_bindings || []).map(item => item.evidence_id);
  return [...new Set(bound)].filter(id =>
    typeof id === 'string' && id.startsWith('WEB-') && ids.has(id) && !cited.has(id));
}
