from collections import defaultdict
from typing import Dict, List
from extraction_agent import ExtractedCase

class IndexingAgent:
  def __init__(self):
    #inverted index: keyword -> list of reported_ids
    self.keyword_index: Dict[str, List[str]] = defaultdict(list)
    self.cases: Dict[str, ExtractedCase] = {}

  def add_case(self, case:ExtractedCase):
    self.cases[case.report_id] = case
    for kw in case.tags:
      if case.report_id not in self.keyword_index[kw]:
        self.keyword_index[kw].append(case.report_id)

  def search(self,query: str) -> List[ExtractedCase]:
    #simple search -> lower case + token match
    q = query.lower()
    ids = self.keyword_index.get(q,[])
    return [self.cases[i] for i in ids]
