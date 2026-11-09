-- b02-lookup-work-by-title.sql
-- Question: When was "Music and Brain Circuitry: Strategies for Strengthening Evidence-Based Research for Music-Based Interventions" published?
-- Pattern: point lookup on works.title

SELECT id, title, publication_date
FROM works
WHERE title = 'Music and Brain Circuitry: Strategies for Strengthening Evidence-Based Research for Music-Based Interventions';
