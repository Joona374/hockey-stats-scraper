# Finnish Ice Hockey Goalie Stats Scraper

A small Python project built to **practice web scraping and reverse engineering** by collecting Finnish junior and national team **goalie statistics** into a local SQLite database.

I built this to understand how real-world stats sites expose data, how scraping barriers work, and how to design a replayable data collection pipeline.

---

## What it does

* Scrapes **per-game goalie stats** from Finnish hockey sites
* Covers junior levels **U14–U20** by default (configurable)
* Stores everything in a structured **SQLite database**
* Includes a ready-to-use `data.db`, but scraping can be re-run to update it

---

## Tech

* Python
* Requests / HTML parsing
* SQLite

## Example Analyses and Visualizations

Here are four example graphs demonstrating what insights can be drawn from the goalie statistics dataset:

### 1. U16 to U18 Progression Probability
![U16 to U18 Probability](images/u16_to_u18_probability.png)

This bar chart shows the probability of goalies reaching U18 SM level based on games played between ages 14-16. Goalies with more early exposure (more games) have higher chances of advancing to the top junior level, highlighting the importance of early competitive experience.

### 2. Workload vs Performance (U20 SM)
![Workload vs Performance](images/workload_vs_performance_u20.png)

This plot examines how game workload affects save percentage for U20 SM goalies. It bins goalies by total games played in a season and shows mean save percentage, revealing potential relationships between playing time and performance.

### 3. Rest Effects on Performance
![Rest Effects](images/rest_vs_performance_levels_77_81_88.png)

This line chart displays how days of rest between games impact save percentage and goals allowed across different junior levels (U20, U18, U16 SM). The analysis shows performance trends based on recovery time between matches.

### 4. Pohjola Camp Attendance by National Team Level
![Pohjola Camp Analysis](images/pohjola_predicts_nt.png)

This bar chart shows the percentage of goalies who participated in Pohjola camp (a development camp for young prospects) among those who later played for Finnish national teams at different age levels (U20, U18, U17, U16). Higher participation rates at younger levels suggest the camp effectively identifies and develops national team talent.
