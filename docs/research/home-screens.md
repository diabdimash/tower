# Home and start screens in engineering and analysis desktop apps

Research note, December 2026. Question: how do professional analysis and engineering tools build their home or start screen, and which home-screen patterns do design systems accept? Context: Tower 2 has up to 6 analysis types that never share data, each with its own scans or flaws, batches and presets.

Sources are vendor help pages and official design-system guidance. Where I could not open a primary page, or could only read a search-engine excerpt of it, I say so.

## Summary: 8 named patterns

1. **Launch chooser.** A small modal at startup with 3 to 6 big choices: new X, open, recent, tutorial. Examples: Abaqus Start Session, COMSOL New window, UltraVision Startup.
2. **Recents-first start page.** A list of recent work is the main region, with a short column of "create / open" actions beside it. Examples: Visual Studio start window, JetBrains, ArcGIS Pro, Fusion, QGIS.
3. **New-by-type gallery.** A catalog of analysis types or templates, grouped by kind of problem, that starts a new item. Examples: Ansys Workbench Toolbox, ArcGIS Pro templates, JupyterLab Launcher, Visual Studio templates.
4. **Personal work hub ("For you").** Tabs or sections for Assigned, Recently worked on, Viewed and Starred. Examples: Jira "For you", Power BI Home, Tableau.
5. **Action inbox / to-dos.** A queue of items that need the user's action, with triage controls. Examples: Linear Inbox, Fiori My Home "To Dos", Jira "Recommended".
6. **Scoped overview page.** Cards about one domain: status counts, events, details, with links into the work. Examples: SAP Fiori Overview Page, PatternFly dashboard, Carbon presentation dashboard.
7. **Launchpad of spaces.** The top level is a set of independent spaces, one per role or domain. Each space has its own pages and sections. Example: SAP Fiori launchpad spaces and pages.
8. **Resume or skip home.** A setting reopens the last project or goes straight to a blank or new item. Examples: VS Code `workbench.startupEditor`, ArcGIS Pro, Fusion, COMSOL, IntelliJ.

Learning and news content (walkthroughs, "Learn" tabs, news feeds) appears in many products as a secondary region. It is not a pattern of its own (see anti-patterns).

---

## 1. Launch chooser (start dialog)

**What it shows.** A modal or small window shown at launch with a few large buttons, each one a distinct way to begin. It may also include a short recent-files list.

**Examples.**
- **Abaqus/CAE Start Session dialog.** It offers "Create Model Database" (with a Standard/Explicit or an Electromagnetic model), "Open Database", "Run Script", "Start Tutorial", and "Recent Files", which lists the five most recently opened databases. [Abaqus 2025 docs (VT mirror)](https://docs.software.vt.edu/abaqusv2025/English/SIMACAEGSARefMap/simagsa-c-absstartcae.htm)
- **COMSOL New window.** It offers Model Wizard (a guided choice of space dimension, then physics, then study) and Blank Model. A "Show on startup" checkbox is selected by default. Clearing it opens the desktop directly. [COMSOL 6.4: Open a New Window](https://doc.comsol.com/6.4/doc/com.comsol.help.comsol/comsol_ref_environment.18.42.html), [The Model Wizard](https://doc.comsol.com/6.4/doc/com.comsol.help.comsol/comsol_ref_environment.18.43.html)
- **Zetec/Eddyfi UltraVision Startup window.** This is an NDT example. The guide says "From the Startup window, select Analyze Data". Figure 1 of the guide shows three large buttons: Connect to Instrument, Calculator and Ray Tracing, and Analyze Data. I read those labels from the figure image. Once the user is in analysis mode, files are opened from the toolbar or with File > Open Data File. [Eddyfi UltraVision 3.12R22 How-To Guide, p.5–6](https://www.eddyfi.com/doc/Software/Quick_Setup_Guide_Compatibility_with_Capture_and_Acquire_data_file_RevA.pdf)

**When it fits.** The app has a few mutually exclusive modes, and the user must pick one before anything useful can be shown.

**When it doesn't fit.** Users return many times a day to ongoing work. A modal blocks the shell and cannot show status, such as running jobs or stale items.

**Tower notes.** "Which analysis type?" is a launch-chooser decision. But Tower users also need status and resume, so a modal alone is too thin. The useful lesson is UltraVision's one-click mode entry: the analysis-type choice should cost one click.

## 2. Recents-first start page

**What it shows.** The largest region is a list of recent items, usually searchable, pinnable or groupable. A narrow column of verbs sits beside it: new, open, clone or import. A secondary link leads to learning content.

**Examples.**
- **Visual Studio 2019+ start window.** Microsoft's design write-up says first-time users found the IDE "overwhelming with no clear guidance". The redesign made recent projects "the most prominent area". Beside them are Clone, Open project, Open folder and Create new project, plus "Continue without code". [Get to code: how we designed the new start window](https://devblogs.microsoft.com/visualstudio/get-to-code-how-we-designed-the-new-visual-studio-start-window/). The startup choices are Start window, Most recent solution, or Empty environment. [Customize startup](https://learn.microsoft.com/en-us/visualstudio/ide/customizing-the-start-page-for-visual-studio?view=vs-2022)
- **IntelliJ IDEA Home/Welcome screen.** It lists recent projects with search, user-defined groups ("Groups make navigation simpler…"), custom project icons, and an "open all projects in a group" action. [Open, move and close projects](https://www.jetbrains.com/help/idea/open-close-and-move-projects.html)
- **ArcGIS Pro start page, Home tab.** It offers: create a project from a default template; start a temporary project; open from the recent-projects list, shown as a List or Tiles view; "Open another project"; and create from recent templates. A Learning Resources tab sits alongside. [Start your work](https://doc.esri.com/en/arcgis-pro/latest/help/projects/start-your-work.html). A search excerpt of Esri's open-a-project page says up to 50 recent projects are listed. I did not open that page. [Open a project](https://doc.esri.com/en/arcgis-pro/latest/help/projects/open-a-project.html)
- **Autodesk Fusion Home, "My Fusion" page.** "Start working" shortcuts (create design, create project, open, upload) sit above a Recents list. The list has search, filter, sort, list/grid views and configurable columns. Other pages are Projects (hub browsing) and Samples. [Fusion Home](https://help.autodesk.com/cloudhelp/ENU/Fusion-GetStarted/files/GS-HOME-TAB.htm)
- **QGIS Welcome page.** It "can display the 'News' feed, the project template(s) and the most recent projects", with thumbnails. [QGIS 3.44 configuration](https://docs.qgis.org/3.44/en/docs/user_manual/introduction/qgis_configuration.html)
- **SOLIDWORKS Welcome dialog.** Tabs are Home, Recent, Learn and Alerts. I took this from search excerpts of the 2018 help. My direct fetch returned only the help shell. [Welcome Dialog Box](https://help.solidworks.com/2018/English/SolidWorks/Sldworks/c_welcome_dialog_box.htm)

**When it fits.** Work is long-lived and gets reopened. This is the default for every IDE, CAD and GIS tool in this survey.

**When it doesn't fit.** If "recent" mixes unrelated kinds of item, the list loses meaning. A flat recent list also shows nothing about status.

**Tower notes.** A recents table per analysis type, with columns for type, name, last modified and status, matches this pattern and Tower's dense table style. NN/g's research supports recent lists because recognition is easier than recall: "Something you've used very recently has higher activation". [Recognition and recall](https://www.nngroup.com/articles/recognition-and-recall/)

## 3. New-by-type gallery (template / analysis-system catalog)

**What it shows.** A catalog of the kinds of thing you can create, grouped by problem type, often filtered by license. Picking one creates a typed item with the right inputs.

**Examples.**
- **Ansys Workbench Toolbox.** It has four groups. Analysis Systems are "Systems that match the workflow required to solve particular types of problems". Component Systems, Custom Systems and Design Exploration are the others. "Which systems are shown in the Toolbox depends on the licenses that exist on your system." Users hide systems via View > Toolbox Customization, and start one by dragging it into the Project Schematic or double-clicking it. [Ansys help: Toolbox](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/cfx_intr/cfxANSYANSYTool.html), [Static Structural](https://ansyshelp.ansys.com/public/views/secured/corp/v252/en/wb2_help/wb2h_structstaticAN.html)
- **Visual Studio "Create a new project".** Templates are grouped by application type, not by language. The dialog has search, filters and a list of recent templates. [VS start window design](https://devblogs.microsoft.com/visualstudio/get-to-code-how-we-designed-the-new-visual-studio-start-window/)
- **JupyterLab Launcher.** The "+" button opens a Launcher tab "which enables you to pick an activity and kernel". [JupyterLab: files](https://jupyterlab.readthedocs.io/en/stable/user/files.html)
- **TWI IntegriWISE.** This is a fitness-for-service example. It has "assessment modules for different damage mechanisms" (metal loss, pitting, laminations, hydrogen damage, dents, gouges). "Each different assessment has its own data entry screen." [IntegriWISE e-flyer (TWI PDF)](https://www.twi-global.com/locations/middle-east/technical-services/twi-software/twi-software-images/integriwise-eflyer-10-02-20.pdf)
- **Quest Integrity Signal FFS.** Its product page says the tool "Guides users through complex calculations with an intuitive wizard interface". It also refers to a "Signal FFS Home", but I found no public description of that Home. [Signal FFS](https://www.questintegrity.com/software-products/signal-fitness-for-service/)

**When it fits.** The product has distinct analysis types with different inputs. This is the closest industry match to Tower's API 579 Parts and BS 7910 modules.

**When it doesn't fit.** As the whole home. A gallery answers "start new" but not "resume" or "what needs attention".

**Tower notes.** Ansys's license-driven visibility is a direct precedent for showing only the analysis types a user has. Its separation of "analysis systems" from "component systems" maps onto Tower's analysis types versus shared tools such as presets.

## 4. Personal work hub ("For you" / "Your work")

**What it shows.** Tabs or sections scoped to the current user: assigned, worked on, viewed, starred or favorites. Sometimes a recommendations feed is added.

**Examples.**
- **Jira "For you".** It has a recommended-spaces strip, then tabs: Recommended, Assigned to me ("work items… that aren't done yet"), Starred, Worked on and Viewed. [What is the For you page](https://support.atlassian.com/jira-software-cloud/docs/what-is-the-for-you-page/)
- **Power BI Home.** "Your landing page with recent items, favorites, and recommendations." Create, Apps, Workspaces and Learn are separate navigation items, not Home content. [Navigate the Power BI service](https://learn.microsoft.com/en-us/power-bi/consumer/end-user-home)
- **Tableau.** Quick-access areas are Recents, Favorites, Collections, Personal Space and Shared with Me. Explore lists all content with list/grid views and sorting. [Tour your Tableau site](https://help.tableau.com/current/pro/desktop/en-us/navigating.htm)

**When it fits.** Many items, many users, and work that is assigned or shared.

**When it doesn't fit.** A single-user desktop tool, where "Assigned to me" and "Shared" are empty by construction.

**Tower notes.** Keep Worked on (recents) and Starred (pinned). Drop the social tabs. Tower is a local single-user app, so "assigned" and "shared" are probably not applicable; check this against the v2 product scope.

## 5. Action inbox / to-dos

**What it shows.** A queue of items that need a decision or action, with per-item triage controls (mark done, snooze, open) and filters.

**Examples.**
- **Linear Inbox.** It has a Priority tab for "notifications that need your attention", mark read/unread, snooze, keyboard navigation (J/K), and filters by assignee, team, project and priority. [Linear Inbox](https://linear.app/docs/inbox)
- **SAP Fiori "My Home" To Dos section.** It appears only if the user has the My Inbox, Task Center or My Situations apps, and its tabs mirror those apps. I took this from search excerpts of SAP's design-system page. Direct fetches of sap.com returned HTTP 403. [My Home in SAP S/4HANA Cloud](https://www.sap.com/design-system/fiori-design-web/v1-148/discover/sap-products/sap-s4hana-only/s4hana-product-home-page-my-home)
- **Jira "Recommended" tab.** It holds groups such as "Review work due soon" and "Approve waiting work". [For you page](https://support.atlassian.com/jira-software-cloud/docs/what-is-the-for-you-page/)
- **PatternFly "Events" card.** It lists time-based items such as alerts and tasks. PatternFly's "Aggregate status" card shows only non-zero exception counts, linked to details. [PatternFly dashboard guidelines](https://www.patternfly.org/patterns/dashboard/design-guidelines)

**When it fits.** The system can compute that something needs action. In Tower that means stale results, where the grid or inputs changed since the last calculation, and failed batch items.

**When it doesn't fit.** If nothing is actionable, an empty inbox is noise. It should collapse instead.

**Tower notes.** "Needs (re)assessing" is exactly this pattern. PatternFly's rule of showing only non-zero exceptions, with links, fits a calm design.

## 6. Scoped overview page (domain dashboard)

**What it shows.** A grid of cards for one domain. Each card holds one metric or one closely related group: status counts, a trend, a short list, details. Cards link into the apps where the work happens.

**Examples.**
- **SAP Fiori Overview Page.** It provides "quick access to vital business information at a glance". Each page covers one business area, "such as procurement or sales". Each card "is bound to a single entity set". Cards sit in up to five responsive columns, an app-level smart filter applies to all of them, and clickable areas navigate into related apps. [SAP Help: Overview Pages](https://help.sap.com/doc/saphelp_nw751abap/7.51.0/en-US/c6/4ef8c6c65d4effbfd512e9c9aa5044/content.htm)
- **PatternFly dashboard.** Card types are aggregate status, trend, utilization, details and events. A "dashbar" variant is a small strip at the top of an app for critical current state. [PatternFly dashboard](https://www.patternfly.org/patterns/dashboard/design-guidelines)
- **IBM Carbon.** It separates presentation dashboards (current KPIs, "Limit the number of metrics") from exploration dashboards (filter, drill down). [Carbon: Dashboards](https://carbondesignsystem.com/data-visualization/dashboards/)
- **NN/g.** It separates operational dashboards (time-sensitive, continuously changing) from analytical ones, and wants an "at-a-glance, single-screen view". [Dashboards: making charts easier to understand](https://www.nngroup.com/articles/dashboards-preattentive/)

**When it fits.** Inside one domain, where the counts mean something together (for example, all scans of one analysis type).

**When it doesn't fit.** Across unrelated domains. Fiori scopes overview pages to one business area, not to the whole system.

**Tower notes.** An overview per analysis type is a good fit: scans by status, stale count, running batches. One global overview that adds up corrosion and fatigue numbers is not.

## 7. Launchpad of spaces (module hub)

**What it shows.** Top-level navigation lists spaces, one per role or domain. Each space holds pages, sections and tiles. An optional personal "My Home" comes first.

**Examples.**
- **SAP Fiori launchpad spaces and pages.** Spaces appear in the top navigation bar. SAP's guidance:
  - Best practice is one space per business role.
  - A space should have one to five pages, each for one business task.
  - "A page should consist of two to five sections ordered from insight (top-left) to action (bottom right)."
  - A section should have three to seven tiles.
  - A page should have about 25 tiles in total.

  [SAP Learning: Creating SAP Fiori Spaces and Pages](https://learning.sap.com/courses/learning-the-basics-of-sap-fiori/creating-sap-fiori-spaces-and-pages_a13f2740-7386-4c78-9f37-4248268a8b35)
- **Fiori "My Home".** It is the first space if activated. Its sections are To Dos, News, Pages (at most 8 favorite pages), Apps (favorites, most used, recently used, recommended) and Insights. I took this from search excerpts only; the page returned HTTP 403. [My Home](https://www.sap.com/design-system/fiori-design-web/v1-148/discover/sap-products/sap-s4hana-only/s4hana-product-home-page-my-home)

**When it fits.** Several independent modules or roles that each need their own front page.

**When it doesn't fit.** A single module. It is also a poor fit when the personal home is expected to be hand-curated: NN/g found "many users will simply use the default My Page without customizing it". [NN/g: Intranet portals](https://www.nngroup.com/articles/intranet-portals-personalization/)

## 8. Resume or skip home (configurable startup)

**What it shows.** No home at all. The app reopens the last project, a default project or a blank item. The home stays reachable from a menu.

**Examples.**
- **VS Code.** `workbench.startupEditor` values include `gettingStarted`, `readme`, `newUntitledFile` and `none`. [VS Code 1.57 release notes](https://code.visualstudio.com/updates/v1_57)
- **ArcGIS Pro.** Options are "Without a project template" (no start page) or "With a default project". [Start your work](https://doc.esri.com/en/arcgis-pro/latest/help/projects/start-your-work.html)
- **Fusion.** The Start-Up Experience setting is either Home or Default Design Type. [Fusion Home](https://help.autodesk.com/cloudhelp/ENU/Fusion-GetStarted/files/GS-HOME-TAB.htm)
- **COMSOL.** The "Show on startup" checkbox controls the New window. [COMSOL New window](https://doc.comsol.com/6.4/doc/com.comsol.help.comsol/comsol_ref_environment.18.42.html)
- **IntelliJ.** It reopens the most recent project by default. [JetBrains help](https://www.jetbrains.com/help/idea/open-close-and-move-projects.html)
- **Visual Studio.** Choices are Start window, Most recent solution, or Empty environment. [Customize startup](https://learn.microsoft.com/en-us/visualstudio/ide/customizing-the-start-page-for-visual-studio?view=vs-2022)

**When it fits.** Expert users who work on one item for days.

**Tower notes.** Almost every product in this survey offers this escape hatch. It is cheap to add, for example "On launch: Home / last analysis type / last item".

---

## How multi-module apps handle a home with independent modules

What the sources show about per-module versus global content:

- **Fiori launchpad.** It uses one space per role or topic, and each space has its own pages and sections. Content in a space comes from the catalogs assigned to the user's roles. Tiles from catalogs outside the user's roles are not visible to the user. The only global level is the optional "My Home": favorite pages and apps, recently used apps, to-dos and news. It is a set of shortcuts and queues, not combined metrics. Overview pages are per business area. [SAP Learning](https://learning.sap.com/courses/learning-the-basics-of-sap-fiori/creating-sap-fiori-spaces-and-pages_a13f2740-7386-4c78-9f37-4248268a8b35), [SAP Help OVP](https://help.sap.com/doc/saphelp_nw751abap/7.51.0/en-US/c6/4ef8c6c65d4effbfd512e9c9aa5044/content.htm)
- **Ansys Workbench.** Its "home" is a typed catalog. Each analysis system is a separate workflow, filtered by license. Nothing global is shown beyond the project schematic. [Ansys Toolbox](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/cfx_intr/cfxANSYANSYTool.html)
- **ArcGIS Pro.** The start page is global: recent projects plus templates. Templates are how domain-specific starting points are offered. [Start your work](https://doc.esri.com/en/arcgis-pro/latest/help/projects/start-your-work.html)
- **Power BI.** Home is global but personal (recents, favorites, recommendations). Workspaces, which are the module-like containers, are separate destinations in the left navigation. [Power BI navigation](https://learn.microsoft.com/en-us/power-bi/consumer/end-user-home)
- **TWI IntegriWISE.** It organizes work as a tree (Plant → Facility → Equipment → Component → Assessment) rather than by module. Each assessment type has its own data-entry screen. [IntegriWISE e-flyer](https://www.twi-global.com/locations/middle-east/technical-services/twi-software/twi-software-images/integriwise-eflyer-10-02-20.pdf)
- **Windows navigation guidance.** Use a flat structure when pages "are clearly distinct from each other" and there are fewer than 8 of them. Use left navigation when "there are many navigation items (more than 5)". Add a breadcrumb beyond two levels. [Navigation basics for Windows apps](https://learn.microsoft.com/en-us/windows/apps/design/basics/navigation-basics)

**Pattern across these products.** The global level holds *shortcuts and queues*: recents, pinned items, to-dos, plus an entry point into each module. Each module holds its own *overview and metrics*. None of the sources build a global page that adds up metrics across unrelated modules. Fiori scopes overview pages to one business area. PatternFly says a card should convey "a single metric or a group of closely related metrics". For Tower this suggests:

- a thin global home: one entry per analysis type, recent items tagged by type, a needs-attention queue, and running jobs;
- a per-analysis-type home holding the overview cards and tables.

## Anti-patterns the sources warn about

- **Too many metrics or unrelated metrics on one card or page.** Carbon: "Limit the number of metrics". Show "key metrics tied to the business problem and nothing more". [Carbon](https://carbondesignsystem.com/data-visualization/dashboards/). PatternFly warns against overloaded cards. [PatternFly](https://www.patternfly.org/patterns/dashboard/design-guidelines)
- **Combining data across domains.** No source names this as an anti-pattern outright. It follows from Fiori's one-business-area overview pages and PatternFly's "closely related metrics" rule (sources above). This is an inference, not a quoted rule.
- **Dashboards used for exploration.** NN/g: dashboards are "not intended as expansive views of complex data". It also advises against pie charts, donuts, gauges and treemaps on dashboards. [NN/g](https://www.nngroup.com/articles/dashboards-preattentive/)
- **Cards where users compare or scan lists.** NN/g: "Card layouts are less scannable than lists". "Cards are also a poor choice when users need to compare between multiple options." Use a list for homogeneous items. [NN/g: Cards](https://www.nngroup.com/articles/cards-component/). This supports tables over card grids for scans, batches and recents.
- **Overwhelming first view.** Visual Studio's research found its old first view "overwhelming with no clear guidance". The fix was fewer choices with recents made prominent. [VS design blog](https://devblogs.microsoft.com/visualstudio/get-to-code-how-we-designed-the-new-visual-studio-start-window/). Windows guidance: "Don't overwhelm users with many navigation options." [Navigation basics](https://learn.microsoft.com/en-us/windows/apps/design/basics/navigation-basics)
- **Relying on users to customize the home.** NN/g: "customization usually works poorly". Defaults must be good. [NN/g portals](https://www.nngroup.com/articles/intranet-portals-personalization/)
- **Permanent onboarding and news taking primary space.** VS Code moves recents into the space once walkthroughs are completed or dismissed: it "rearranges the contents to double the number of recent workspaces accessible with one click". [VS Code 1.57](https://code.visualstudio.com/updates/v1_57). News feeds (QGIS, Bentley AutoPIPE: "Bentley AutoPIPE News feed (default setting)", [Bentley Communities](https://communities.bentley.com/products/pipe_stress_analysis/w/pipe_stress_analysis__wiki/32825.start-autopipe-connect-11-00-xx-xx-for-first-time)) are common. None of the design-system sources recommends them as primary content.
- **Dynamic cards that push other cards around.** PatternFly says to give dynamic lists a fixed height with scrolling. [PatternFly](https://www.patternfly.org/patterns/dashboard/design-guidelines)

## Gaps and unverified items

- **NDT software.** I found no public documentation of a start or home screen for Evident OmniPC, WeldSight or NDT SetupBuilder, Eddyfi Capture, or Sonatest. Evident's product pages describe only features. UltraVision is the only NDT start screen documented here.
- **Integrity tools.** I found no public UI documentation for CrackWISE, DNV Synergi Pipeline or Sesam, or ROSEN and Baker Hughes portals. For Signal FFS I found only the "wizard" and "Home" mentions above. The IntegriWISE description comes from a marketing flyer, not a manual.
- **Siemens NX home, MATLAB Home page, Apple HIG "Launching".** Not verified. The Apple page did not render for my fetch. Search excerpts suggest MATLAB added a Home page in R2026a, but I could not confirm this. What I did confirm for MATLAB is that the Home tab offers Open > Recent Files and Recent Projects. [MathWorks](https://www.mathworks.com/help/matlab/matlab_env/manage-files-and-folders.html)
- **Pages I could not open.** SAP Fiori design-system pages on sap.com returned HTTP 403. The Fiori My Home details above come from search-engine excerpts. Launchpad and overview-page claims come from SAP Learning and SAP Help pages that I did read.
- **Visual Studio and VS Code layouts.** The Visual Studio start window description comes from Microsoft's 2018 design blog. Newer releases moved to a tabbed Welcome page ([2023 devblog](https://devblogs.microsoft.com/visualstudio/welcome-experience), not read in full). The current VS Code Welcome section names (Start, Recent, Walkthroughs) are unverified.
- **Screenshots.** I did not view product screenshots except Figure 1 of the UltraVision PDF, where I read the button labels.
