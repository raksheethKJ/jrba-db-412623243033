
-- Mullai Medicals: Performance Indexes
-- Maximum four indexes

-- Index 1: Customer filtering and bill date ordering
CREATE INDEX IF NOT EXISTS idx_bills_customer_time
ON bills(customer_id, bill_time);

-- Index 2: Medicine to batch lookup
CREATE INDEX IF NOT EXISTS idx_batches_medicine
ON batches(medicine_id);

-- Index 3: Bill items lookup by batch
CREATE INDEX IF NOT EXISTS idx_bill_items_batch
ON bill_items(batch_id);

-- Index 4: Bill date filtering
CREATE INDEX IF NOT EXISTS idx_bills_time
ON bills(bill_time);

-- Update query planner statistics
ANALYZE;
