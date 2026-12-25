# Understanding Automatically Generated Agent Name Headings in ArchivesSpace

**Will Nyarko · Special Collections Metadata Services · RITM0417336**

Last updated 12/25/2026

## Why did a date appear in the heading?

For two people, the ArchivesSpace staff interface showed full dates after their names. The corresponding Library of Congress Name Authority File headings omitted those dates. In both ArchivesSpace records, the **Dates** field on the displayed name form was empty.

ArchivesSpace drew those dates from **Dates of Existence**, a separate part of the agent record, when generating the **Sort Name**. That distinction gave archivists a way to keep the biographical dates and maintain a shorter heading.

## How ArchivesSpace selected the dates

I compared ten personal agent records with automatic generation enabled. I then ran the ArchivesSpace 3.3.1 personal name formatter locally with each display name and its associated Dates of Existence. It reproduced all ten saved Sort Names exactly.

| Dates on the name form | Dates of Existence | Records | Generated Sort Name, illustrated with fictional data |
| --- | --- | ---: | --- |
| Absent | Absent | 1 | Ellison, Mina |
| Present | Absent | 5 | Ellison, Mina, 1924-2009 |
| Absent | Present | 2 | Ellison, Mina (1924-06-18) |
| Present | Present | 2 | Ellison, Mina, 1924-2009 |

[Name form dates take precedence](https://github.com/archivesspace/archivesspace/blob/v3.3.1/backend/app/model/mixins/agent_name_dates.rb#L41-L46). The [personal name formatter](https://github.com/archivesspace/archivesspace/blob/v3.3.1/backend/app/model/mixins/sort_name_processor.rb#L102-L129) appends them after a comma. When that field is absent, the formatter can use the first Date of Existence in parentheses. A [date expression](https://github.com/archivesspace/archivesspace/blob/v3.3.1/backend/app/model/mixins/sort_name_processor.rb#L21-L62) can supply a full date, including the month and day.

## Keeping the date while changing the heading

Suppose the authorized heading for the fictional person above is *Ellison, Mina*. The archivist wants to retain the birth date for identification.

| Field | Before | After saving |
| --- | --- | --- |
| Primary Part of Name | Ellison | Ellison |
| Rest of Name | Mina | Mina |
| Dates on the name form | Empty | Empty |
| Dates of Existence, single date expression | 1924-06-18 | 1924-06-18 |
| Automatically generate | Selected | Cleared |
| Sort Name | Ellison, Mina (1924-06-18) | Ellison, Mina |

On the name form marked **Authorized** and **Display Name**, clearing **Automatically generate** [makes Sort Name editable](https://github.com/archivesspace/archivesspace/blob/v3.3.1/frontend/app/assets/javascripts/agents.crud.js#L46-L82). The existing date can still be visible at that point. Enter the intended heading in **Sort Name**, save the record and reopen it to check the result.

## Checking the saved record

I compared four pairs of saved records. In all four, the later staff heading omitted the dates. The API showed that the structured Dates of Existence values were intact. The two name forms with dates of their own also retained those values.

For an independent check, compare the saved heading with `display_name.sort_name` and the agent’s `title`. Confirm that `sort_name_auto_generate` is false on the display name. Then compare `display_name.dates` and `dates_of_existence` before and after the edit. Check variant names separately, including spacing that can be hard to see on screen.

## When to maintain a heading manually

Dates can distinguish people who share a name. Check the authority record and local descriptive practice before deciding whether to omit them. If an archivist maintains a Sort Name manually, later changes to the name or dates warrant a fresh review of the heading.
