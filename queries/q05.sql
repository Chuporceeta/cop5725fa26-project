-- q05.sql
-- Question: For each work, which referenced works have a same funder (and who are they)?
-- Difficulty: medium

SELECT w.id AS work_id, w.title AS work_title, wc.id AS reference_id, wc.title AS cited_work, fs.name AS funder
FROM works w
JOIN citations c ON w.id = c.work_id
JOIN funding fw ON w.id = fw.work_id
JOIN funding fc ON c.reference_id = fc.work_id
JOIN funders fs ON fs.id = fw.funder_id
JOIN works wc ON wc.id = c.reference_id
WHERE fw.funder_id = fc.funder_id;
