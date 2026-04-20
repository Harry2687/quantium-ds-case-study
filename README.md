# Quantium NYC Data Scientist Case Study

This is the working repository for my technical interview with Quantium for a Data Scientist position in NYC.

## Instructions from Interviewer

### Details

This case study is split into two parts and designed to assess your **problem solving, data wrangling, AI familiarity and communication skills**.

### Part one

This time is to familiarize yourself with the data and complete any cleaning and pre-processing that you think will benefit you. We recommend spending ~2 hours in preparation for your interview.

### Part two - to be scheduled

We will book in a 2 hour slot next week to complete stage two of the case study interview. It will include:

The first hour to complete the case study independently
The second hour to present your case study findings, methodology and analytical approach (40 minutes) followed by live code review (unrelated to case study) discussion with the team (20 minutes)

### Materials included

Overall there are five files, but the two main files are:

- *UN Case Study – Part One*: the PDF has the context for the case study
- *UN Case Study – Data*: this Excel document contains all the data required to complete the case study

To assist, I’ve also attached three extra Excel files (all with Appendix in the title). They contain the exact same data as ”UN Case Study – Data” mentioned above, just split into separate files instead of sheets (should you prefer that).

### When completing the case study

- You're free to work with the files in a way that's convenient for you
- You're welcome to use any tool(s) and programming language(s) you would like
- You can Google anything you're unsure of
- You're encouraged to use AI tools (Claude, ChatGPT, etc.) during your preparation
- **Important**: Document how you used AI tools – we'll discuss your AI collaboration approach during the interview

### Next steps

- Familiarize yourself with the data and complete any cleaning and pre-processing that you think will benefit you.

## Notes and Findings

### Data Discrepancy: Total Votes vs. Member Count
In `1-exploratory_analysis.py`, a discrepancy was identified between `total_votes` (sum of YES, NO, and ABSTAIN) and `n_members` (the cumulative count of current UN members based on their join dates). The case study documentation states that **voting is mandatory** for all member states. This *could* be because of two reasons:

1.  **Mandatory Voting vs. Participation (Recent Years):**
    For most resolutions (especially after 2000), `total_votes` is consistently **less than** `n_members`. The exact source of this discrepancy is unknown, but it likely stems from members being absent, losing voting rights (e.g., due to arrears), or non-participation that falls outside the explicit "ABSTAIN" count provided in the data.

2.  **Historical and Dissolved States (Early Years):**
    In the early years of the UN (pre-1990s), `total_votes` often **exceeds** `n_members`. This occurs because the `UN Members Data` spreadsheet only lists *current* member states and their original join dates. It does not account for historical states that have since dissolved or been succeeded (e.g., **Czechoslovakia**, **Yugoslavia**, and the **USSR**). While these states cast votes in the `Resolutions Data`, they are missing from the current membership timeline, causing an undercount in the early `n_members` data.