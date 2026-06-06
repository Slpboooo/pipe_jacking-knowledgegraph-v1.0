#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2b 修复路径后运行
"""

import os
import sys

base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_2b_real_neo4j_graph_enhancement_review"
sys.path.insert(0, base)
os.chdir(base)

os.environ['NEO4J_PASSWORD'] = 'SObzR7WzHqoMFrj8e8O69ELs0jrH7arWSNpvKfE9XTQ'
os.environ['NEO4J_URI'] = 'bolt://localhost:7687'
os.environ['NEO4J_USER'] = 'neo4j'

from services.entity_candidate_reviewer import EntityCandidateReviewer
from services.alias_candidate_reviewer import AliasCandidateReviewer
from services.topic_attachment_reviewer import TopicAttachmentReviewer
from services.risk_chain_reviewer import RiskChainReviewer
from services.candidate_review_aggregator import CandidateReviewAggregator
from services.safe_cypher_generator import SafeCypherGenerator

inputs = os.path.join(base, 'inputs')
outputs = os.path.join(base, 'outputs')
reports = os.path.join(base, 'reports')
cypher_dir = os.path.join(base, 'cypher')

print('Step 5: Entity candidates review...')
r1 = EntityCandidateReviewer(inputs, outputs)
r1.connect()
c1 = r1.review_candidates()
r1.save_reviewed(c1)
r1.close()
print('  Entity:', len(c1), 'candidates')

print('Step 6: ALIAS candidates review...')
r2 = AliasCandidateReviewer(inputs, outputs)
r2.connect()
c2 = r2.review_candidates()
r2.save_reviewed(c2)
r2.close()
print('  ALIAS:', len(c2), 'candidates')

print('Step 7: Topic candidates review...')
r3 = TopicAttachmentReviewer(inputs, outputs)
r3.connect()
c3 = r3.review_candidates()
r3.save_reviewed(c3)
r3.close()
print('  Topic:', len(c3), 'candidates')

print('Step 8: Risk chain candidates review...')
r4 = RiskChainReviewer(inputs, outputs)
r4.connect()
c4 = r4.review_candidates()
r4.save_reviewed(c4)
r4.close()
print('  Risk:', len(c4), 'candidates')

print('Step 9: Aggregation...')
agg = CandidateReviewAggregator(inputs, outputs, reports)
all_c = agg.aggregate()
stats = agg.calculate_stats(all_c)
agg.save_all_reviewed(all_c)
report_path, ready = agg.generate_report(all_c, stats)
print('  Total:', stats['total'])
print('  VALID:', stats['valid'])
print('  Ready for V4.3:', ready)

print('Step 11: Safe Cypher generation...')
gen = SafeCypherGenerator(outputs, cypher_dir)
gen.generate_all()

print('All done!')
