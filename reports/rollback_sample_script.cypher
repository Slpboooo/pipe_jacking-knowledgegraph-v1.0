// V4.1b Sample Writeback Rollback Script
// ===========================================

// WARNING: This script removes review feedback properties written by V4.1b.
// Default: NOT auto-executed. Review before running.

// === Restore previous values (if existed) ===
MATCH ()-[r:RELATES_TO]->() WHERE id(r) = 416 SET r.review_decision = 'APPROVE', r.final_status = 'CONFIRMED'

// === Remove review properties (if no previous value) ===
MATCH ()-[r:RELATES_TO]->() WHERE id(r) = 416 REMOVE r.review_decision, r.final_status, r.review_comment, r.reviewer_name, r.review_time, r.review_source, r.reviewed, r.match_confidence, r.match_strategy_used, r.feedback_record_id, r.need_kg_update, r.need_llm_context_update, r.need_design_parameter_update
