# Power BI dashboard

**Data:** `football_fans_dashboard.xlsx` (sheets: Matches (5,700 rows) and Seasons), written from the notebook outputs. **Theme:** `pencil_on_paper_theme.json` (View → Themes → Browse for themes), matching the charts and the video.

## Build (Power BI Desktop or app.powerbi.com → Create → Excel)

1. Get data → Excel workbook → `football_fans_dashboard.xlsx` → tick every sheet → Load.
2. Apply the theme. Page size 16:9, background #F6F3EC.
3. Visuals:
   * Card: average of `pts_diff` filtered to crowd_group = With crowds vs Empty stadiums (home minus away points per match)
   * Clustered column: Seasons[season] on x, Seasons[home_adv_pts] on y, legend Seasons[crowd]
   * 100% stacked bar: Matches[crowd_group] on y, count of Matches[result] by Matches[result]
   * Slicers: Matches[season], Matches[home] (pick your club)
   * Table: Matches[home], average home_pts, average away_pts, count of matches, by crowd_group
4. Title text box: the project's one-line result from the README. Save as `dashboard.pbix` in this folder.
