## Reconstruction A

This reconstruction matches my schema almost exactly. The only differences are very minor:

- the reviewer renamed my `"references"` table to `work_references` to avoid possible confusion with the reserved keyword - an inconsequential change, our versions are essentially equally correct, though I did rename this table to `citations` for simplicity
- the reviewer added `ON DELETE CASCADE` to all of the foreign keys in my relationship tables, whereas my schema leaves this unspecified (so it follows the default of `NO ACTION`) - this detail does not appear in the diagram, so it was an arbitrary choice on their part

## Reconstruction B

This reconstruction also matches my schema almost exactly, the small differences being:

- the reviewer only specified `NOT NULL` on the foreign key columns in my relationship tables, whereas I specified it on all of my table columns - this is a mistake on their part, not noticing the small circle indicating `NOT NULL` in the diagram

## Other notes

My schema has changed slightly since when I created my diagram, meaning the reconstructions will appear more different than they truly were. These changes include:

- allowing some columns across a few tables to be NULL (because I found that they did not always have values in the data like I had though)
- renaming `"references"` to `citations` so as to not have to deal with needing the quotes to differentiate from the keyword
- renaming or removing some columns in a few tables
