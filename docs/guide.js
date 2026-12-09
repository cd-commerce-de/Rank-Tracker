/*
  The text of the Instructions page, in English and German. Edit the words here; app.js draws the page.

  Each language is a list of sections: { id, title, lead, faqs: [ { id, q, a } ] }
    id    = short name used in links (#/instructions/<id>), keep it simple: letters, digits, dashes
    lead  = one or two sentences under the section title (simple HTML)
    q / a = a question and its answer (simple HTML: <b>, <code>, <ul>, <ol>, <li>, <table>, <a>)
  Placeholders inside the text are filled in by the page:
    {{SHEET}}   a button that opens your Google Sheet (only when a sheet is linked in settings.json)
    {{HELP}}    a button that opens the help form
    {{LEGEND}}  the coloured chips of the table legend
*/
window.RT_GUIDE = {
  en: [
    {
      id: "basics",
      title: "The basics",
      lead: "Everything the tracker follows comes from one Google Sheet. For each of your keywords, the tracker looks at the search results of each marketplace, finds your products and records their position (1 = first). This page explains how to change what is tracked and how to read the results.",
      faqs: [
        {
          id: "what", q: "What does the tracker do?",
          a: `<p>Every day it searches each marketplace for each keyword, finds where your product appears in the results and saves that position. The dashboard shows how the positions move from day to day. <b>A lower number is better</b>: 1 means your product is the first result.</p>`
        },
        {
          id: "sheet", q: "Where do I change what is tracked?",
          a: `<p>In the Google Sheet, not in the dashboard. {{SHEET}}</p>
              <p>The sheet has these tabs (the first row of each tab holds the column names: leave them as they are):</p>
              <table class="guide-table">
                <thead><tr><th>Tab</th><th>Columns</th><th>What is required</th></tr></thead>
                <tbody>
                  <tr><td><b>Products</b></td><td><code>project</code> <code>marketplace</code> <code>country</code> <code>product_id</code> <code>sku</code> <code>name</code></td><td><code>project</code>, <code>marketplace</code> and <code>product_id</code>. Country is DE if left empty. <code>sku</code> and <code>name</code> are labels for you.</td></tr>
                  <tr><td><b>Keywords</b></td><td><code>project</code> <code>keyword</code> <code>marketplace</code></td><td><code>project</code> and <code>keyword</code>. The <code>marketplace</code> column is optional.</td></tr>
                </tbody>
              </table>
              <p><b>The project name must be written exactly the same in every tab</b> (copy and paste it): the name is what links the tabs together.</p>`
        },
        {
          id: "combine", q: "How are products and keywords combined?",
          a: `<p>Every product of a project is checked for every keyword of that project, on the marketplace of that product. Example: a project with 3 products and 2 keywords makes 6 checks. You enter each product once and each keyword once. To track a keyword on some marketplaces only, use the <code>marketplace</code> column of the Keywords tab (see <a href="#/instructions/keywords" data-guide-link="keywords">Adding new keywords</a>).</p>`
        },
        {
          id: "marketplaces", q: "Which marketplaces can I use?",
          a: `<p><code>ebay</code>, <code>kaufland</code> and <code>temu</code>. <code>otto</code> can be entered in the sheet, but Otto currently blocks automated searches, so Otto positions are mostly missing (shown as <span class="chip r-blocked">?</span> or <b>·</b>) until a solution is found. Please do not add new Otto keywords for now.</p>`
        }
      ]
    },
    {
      id: "projects",
      title: "Adding a new project",
      lead: "A project is one product line you want to follow, for example “KP (Metal Composter)”. It groups the products (on one or several marketplaces) and the keywords they should be found for.",
      faqs: [
        {
          id: "project-steps", q: "Step by step: how do I add a new project?",
          a: `<ol>
                <li><b>Choose a clear project name</b> and use exactly the same spelling everywhere.</li>
                <li><b>Products tab:</b> add one row per product with <code>project</code>, <code>marketplace</code> (<code>ebay</code>, <code>kaufland</code> or <code>temu</code>), <code>country</code> (<code>DE</code>) and the <code>product_id</code> (see <a href="#/instructions/products" data-guide-link="products">Where do I find the product ID?</a>). <code>sku</code> and <code>name</code> are optional but make the dashboard easier to read.</li>
                <li><b>Keywords tab:</b> add the project's keywords, one row each (<code>project</code>, <code>keyword</code>). Only add keywords that matter: every keyword is a paid lookup (see <a href="#/instructions/keywords" data-guide-link="keywords">Adding new keywords</a>).</li>
                <li><b>Several marketplaces?</b> Fill in the <code>marketplace</code> column on <b>every</b> product row, and use the <code>marketplace</code> column of the Keywords tab to say where each keyword should be tracked (next question).</li>
                <li><b>Optional:</b> add a picture, tags and a note to the project on the Projects page (see <a href="#/instructions/pictures" data-guide-link="pictures">Adding pictures</a>).</li>
                <li><b>Wait for the next sync</b> (usually within the hour, see <a href="#/instructions/sync" data-guide-link="sync">Timing of the sync</a>).</li>
              </ol>
              <p><b>Tip:</b> the <b>+ Create project</b> button on the Projects page builds the rows for you, ready to copy into the sheet.</p>`
        },
        {
          id: "project-multi", q: "My project is on several marketplaces. What do I need to fill in?",
          a: `<p>Three things:</p>
              <ol>
                <li><b>One row per product in the Products tab, each with its own marketplace.</b> The same product on eBay and on Temu is two rows, each with that marketplace's own product ID.</li>
                <li><b>The same project name on all rows</b> of all tabs.</li>
                <li><b>The <code>marketplace</code> column in the Keywords tab</b> for every keyword that should not run everywhere.</li>
              </ol>
              <table class="guide-table">
                <thead><tr><th><code>keyword</code></th><th><code>marketplace</code></th><th>Tracked on</th></tr></thead>
                <tbody>
                  <tr><td>komposter</td><td><code>temu</code></td><td>Temu only</td></tr>
                  <tr><td>metallkomposter</td><td><code>temu, kaufland</code></td><td>Temu and Kaufland</td></tr>
                  <tr><td>komposter xxl</td><td><i>(empty)</i></td><td>every marketplace the project has a product on</td></tr>
                </tbody>
              </table>
              <p>Remember that every marketplace a keyword runs on is a separate paid lookup, so do not leave the cell empty out of habit.</p>`
        },
        {
          id: "project-where", q: "Do I have to register the project anywhere else?",
          a: `<p>No. Once the rows are in the sheet, the tracker finds the project by itself and it appears on the Projects page. A new project shows “Waiting for the first check” until its first readings arrive.</p>`
        },
        {
          id: "project-remove", q: "How do I remove a project?",
          a: `<p>Delete its rows from the Products and Keywords tabs. The project disappears from the dashboard. Its history stays stored and comes back if you add the rows again.</p>`
        }
      ]
    },
    {
      id: "keywords",
      title: "Adding new keywords",
      lead: "Keywords are what costs money. Please add only the keywords you really want to follow.",
      faqs: [
        {
          id: "kw-cost", q: "Why should I keep the keyword list short?",
          a: `<p><b>The tracker is billed per keyword.</b> Every keyword is looked up once a day on every marketplace it is tracked on, and each lookup is a paid request. Products do not add to that cost on their own, because all products of a project are found in the same search results. So the cost grows with <b>keywords × marketplaces × days</b>.</p>
              <ul>
                <li>Add the keywords you would act on (a keyword a shopper really uses to find this product).</li>
                <li>Avoid near-duplicates (singular and plural, word order) unless you know they rank differently.</li>
                <li>Remove keywords you no longer care about.</li>
                <li>Use the <code>marketplace</code> column so a keyword only runs where it matters.</li>
              </ul>`
        },
        {
          id: "kw-add", q: "How do I add a keyword?",
          a: `<p>Keywords tab → new row: <code>project</code> (exactly as in the Products tab), <code>keyword</code> (as a shopper would type it) and, if needed, <code>marketplace</code>. The history of a new keyword starts on the first day it is checked.</p>`
        },
        {
          id: "kw-mp", q: "What do I put in the keyword's marketplace column?",
          a: `<p>Leave it <b>empty</b> to track the keyword on every marketplace the project has products on. Or write one or more marketplaces: <code>temu</code>, <code>ebay</code>, <code>kaufland</code> or a list such as <code>temu, kaufland</code>. Spell them as shown. A misspelled name is reported and ignored: the keyword is then not tracked on that marketplace.</p>`
        },
        {
          id: "kw-remove", q: "How do I stop tracking a keyword?",
          a: `<p>Delete its row from the Keywords tab. It disappears from the dashboard; its history is kept and returns if you add it again.</p>`
        },
        {
          id: "kw-many", q: "Is there a limit to the number of keywords?",
          a: `<p>There is no fixed limit, but long lists take longer to read: not everything may be read on the same day, and the table shows <b>·</b> for what was not reached yet (see <a href="#/instructions/symbols" data-guide-link="symbols">Reading the table</a>). Fewer, better keywords give more reliable daily data.</p>`
        }
      ]
    },
    {
      id: "products",
      title: "Adding new products",
      lead: "A product is one listing you want to find in the results. Add it once and it is tracked for all keywords of its project.",
      faqs: [
        {
          id: "prod-add", q: "How do I add a product?",
          a: `<p>Products tab → new row: <code>project</code> (exactly as elsewhere), <code>marketplace</code> (<code>ebay</code>, <code>kaufland</code> or <code>temu</code>), <code>country</code> (<code>DE</code>), <code>product_id</code> and, if you like, <code>sku</code> and <code>name</code>. The product is checked for every keyword of the project that applies to its marketplace: you do not have to touch the keywords.</p>`
        },
        {
          id: "prod-id", q: "Where do I find the product ID?",
          a: `<p>Open <b>your own listing</b> on the marketplace's website and look at its address:</p>
              <table class="guide-table">
                <thead><tr><th>Marketplace</th><th>The ID is…</th><th>Example</th></tr></thead>
                <tbody>
                  <tr><td>eBay</td><td>the item number after <code>/itm/</code></td><td><code>ebay.de/itm/<b>187749782152</b></code></td></tr>
                  <tr><td>Kaufland</td><td>the number after <code>/product/</code></td><td><code>kaufland.de/product/<b>123456789</b>/</code></td></tr>
                  <tr><td>Temu</td><td>the number after <code>goods_id=</code></td><td><code>temu.com/goods.html?goods_id=<b>609031376741530</b></code></td></tr>
                  <tr><td>Otto</td><td>the code at the end of the address</td><td><code>otto.de/p/…-<b>S01J20B5IBJ</b>/</code></td></tr>
                </tbody>
              </table>`
        },
        {
          id: "prod-multi", q: "The same product is sold on several marketplaces.",
          a: `<p>Add one row per marketplace, each with that marketplace's own product ID and the same project name.</p>`
        },
        {
          id: "prod-new-mp", q: "I added a product on a new marketplace. Does that cost more?",
          a: `<p>Yes, it can: the project's keywords without a marketplace limit are now looked up on that marketplace as well. Limit the keywords first with their <code>marketplace</code> column so only the ones that matter run there.</p>`
        },
        {
          id: "prod-remove", q: "How do I remove a product?",
          a: `<p>Delete its row from the Products tab. It stops being tracked and disappears from the dashboard; its history is kept.</p>`
        }
      ]
    },
    {
      id: "symbols",
      title: "Reading the table: –, · and ?",
      lead: "Each column is a day, each cell shows what the check found. {{LEGEND}}",
      faqs: [
        {
          id: "sym-number", q: "A number",
          a: `<p>The position of your product in the marketplace's search results for that keyword; 1 is first. The colour shows the range: green for 1–3 through red for more than 100.</p>`
        },
        {
          id: "sym-nf", q: "What does “>” followed by a number (for example >24) mean?",
          a: `<p>The tracker looked at the first N results (24 in this example) and your product was not among them: it ranks worse than N. This is a real result, not an error.</p>`
        },
        {
          id: "sym-blocked", q: "What does ? mean, and how is it fixed?",
          a: `<p><span class="chip r-blocked">?</span> means <b>blocked</b>: the tracker tried, but the marketplace did not give a usable results page (bot protection or a temporary error). It says <b>nothing about your ranking</b>: it is not counted as “lost” and it is left out of visibility and averages.</p>
              <p><b>How the tracker deals with it.</b> It tries again by itself, the same day: blocked keywords are retried several times during the day (Temu every 2 hours), and what is still missing is completed at the next hourly pick-up. When a retry works, the ? turns into a number. A ? from an earlier day stays, because a position can only be read at the moment it is checked.</p>
              <p><b>What you can do.</b> Normally nothing: look again later the same day. If the same product or keyword shows ? for several days in a row, tell us with the Help button. Please do not delete and re-add rows: it does not help, and a keyword that already has a good reading today is never read again that day.</p>
              <p>Otto is blocked most of the time at the moment, so Otto shows ? or · for most keywords.</p>`
        },
        {
          id: "sym-dot", q: "What does the small dot · mean?",
          a: `<p><b>·</b> means <b>not checked that day</b>: there is no reading. Typical reasons:</p>
              <ul>
                <li>the keyword or product was added later (its history starts on the first day it is checked);</li>
                <li>the check had not reached it yet (long keyword lists are read over several runs, especially on Temu);</li>
                <li>the keyword is limited to other marketplaces;</li>
                <li>a new project is still waiting for its first check.</li>
              </ul>
              <p><b>What you can do.</b> Usually nothing: it is read at one of the next runs (see <a href="#/instructions/sync" data-guide-link="sync">Timing of the sync</a>). If it is still a dot after a day, check the sheet: same project name in every tab, a valid marketplace and the right product ID.</p>`
        },
        {
          id: "sym-dash", q: "What does the dash – mean?",
          a: `<p><b>–</b> means <b>no value</b>. In the <i>Best</i>, <i>Avg</i> and <i>Found</i> columns it means your product was not found at all in the selected period. In the <i>Change</i> column it means there is nothing to compare yet (a change shows after the second check).</p>
              <p>The <i>Change</i> column also shows ▲ (moved up), ▼ (moved down), = (unchanged), ● new (found for the first time) and ✕ lost (found before, not found now).</p>`
        },
        {
          id: "sym-carried", q: "A cell says “not re-checked today”.",
          a: `<p>Keywords where nothing of yours was found in the last checks are re-checked once a week instead of every day, to save cost. The tooltip tells you when that is the case.</p>`
        }
      ]
    },
    {
      id: "sync",
      title: "Timing of the sync",
      lead: "The tracker runs by itself, so you do not need to press anything.",
      faqs: [
        {
          id: "sync-when", q: "When does it run?",
          a: `<ul>
                <li><b>Once a day, a full check</b> of everything: scheduled for 05:17 UTC (13:17 in the Philippines, 06:17 in Germany in winter).</li>
                <li><b>Every hour, a quick pick-up</b> that only reads what is new (new projects, products and keywords) and completes what is missing.</li>
                <li><b>Blocked keywords are retried during the day</b> (Temu every 2 hours): keywords that were blocked today are tried again.</li>
              </ul>
              <p>Scheduled runs often start late and sometimes one is skipped, so a run can slip by hours. <b>“Last checked”</b> at the top shows when the newest reading was taken. After a run, the dashboard shows the new data within about a minute: refresh the page.</p>`
        },
        {
          id: "sync-new", q: "I added keywords, products or a project. Is it tracked automatically?",
          a: `<p>Yes. Google first needs a few minutes to publish your change in the sheet. The next hourly pick-up then starts tracking it, usually within about an hour; if an hour is skipped, the next daily check does. Until its first reading, a new project shows “Waiting for the first check” and new cells show <b>·</b>.</p>`
        },
        {
          id: "sync-manual", q: "Can I start a sync myself?",
          a: `<p>You do not need to: the tracker syncs by itself (see above). If you need a fresh check urgently, use the <b>Help</b> button and tell us the project and the keywords.</p>`
        },
        {
          id: "sync-missing", q: "My change is not showing. What should I check?",
          a: `<ol>
                <li>Is it saved in the right tab and row of the Google Sheet?</li>
                <li>Is the project spelled exactly the same in every tab, the marketplace one of <code>ebay</code>, <code>kaufland</code>, <code>temu</code>, the product ID correct and the column names untouched?</li>
                <li>Wait for the next hourly pick-up (up to an hour or two), then refresh the page.</li>
                <li>Still nothing? Use the Help button and tell us the project name and what you added.</li>
              </ol>`
        },
        {
          id: "sync-day", q: "What counts as one “day”?",
          a: `<p>Days follow UTC: a new day starts at 08:00 in the Philippines and at 01:00 in Germany in winter (02:00 in summer). A keyword read at any time during that day counts for that day.</p>`
        }
      ]
    },
    {
      id: "pictures",
      title: "Adding pictures to projects",
      lead: "Pictures make the Projects page easier to scan. You add them right here in the tracker: nothing to enter in the sheet.",
      faqs: [
        {
          id: "pic-dashboard", q: "How do I add a picture to a project?",
          a: `<ol>
                <li>Go to the <b>Projects</b> page and open the menu (⋯) of the project's card.</li>
                <li>Choose <b>Picture, tags &amp; note</b>.</li>
                <li>Choose a picture from your computer and press <b>Save picture as …</b>. The tracker shrinks the picture and saves it for you.</li>
              </ol>
              <p>A saved picture appears for everyone after about a minute. In the same window you can also add tags (separated by commas) and a short note that is shown on the project card.</p>`
        },
        {
          id: "pic-missing", q: "My picture does not show.",
          a: `<ul>
                <li>Wait one or two minutes after saving, then refresh the page.</li>
                <li>Very large pictures may not load: use a smaller one.</li>
                <li>Still nothing? Use the Help button and tell us the project name.</li>
              </ul>
              <p>Until a picture works, the card shows a coloured badge.</p>`
        }
      ]
    },
    {
      id: "help",
      title: "Need more help?",
      lead: "If something is unclear or looks wrong, send us a help request.",
      faqs: [
        {
          id: "help-how", q: "How do I ask for help?",
          a: `<p>Press the <b>Help</b> button at the top right of any page. A form opens in a new tab. Please tell us the project name, the marketplace, the keyword or product, what you expected and what you see, and add a screenshot if you can.</p><p>{{HELP}}</p>`
        }
      ]
    }
  ],

  de: [
    {
      id: "basics",
      title: "Die Grundlagen",
      lead: "Alles, was der Tracker verfolgt, kommt aus einer Google-Tabelle. Für jedes Ihrer Keywords sieht der Tracker in den Suchergebnissen jedes Marktplatzes nach, findet Ihre Produkte und speichert deren Position (1 = erster). Diese Seite erklärt, wie Sie ändern, was verfolgt wird, und wie Sie die Ergebnisse lesen.",
      faqs: [
        {
          id: "what", q: "Was macht der Tracker?",
          a: `<p>Er durchsucht jeden Tag jeden Marktplatz nach jedem Keyword, findet, wo Ihr Produkt in den Ergebnissen erscheint, und speichert diese Position. Das Dashboard zeigt, wie sich die Positionen von Tag zu Tag verändern. <b>Eine kleinere Zahl ist besser</b>: 1 bedeutet, dass Ihr Produkt das erste Ergebnis ist.</p>`
        },
        {
          id: "sheet", q: "Wo ändere ich, was verfolgt wird?",
          a: `<p>In der Google-Tabelle, nicht im Dashboard. {{SHEET}}</p>
              <p>Die Tabelle hat diese Tabs (die erste Zeile jedes Tabs enthält die Spaltennamen: bitte unverändert lassen):</p>
              <table class="guide-table">
                <thead><tr><th>Tab</th><th>Spalten</th><th>Was erforderlich ist</th></tr></thead>
                <tbody>
                  <tr><td><b>Products</b></td><td><code>project</code> <code>marketplace</code> <code>country</code> <code>product_id</code> <code>sku</code> <code>name</code></td><td><code>project</code>, <code>marketplace</code> und <code>product_id</code>. Ohne Länderangabe gilt DE. <code>sku</code> und <code>name</code> sind Beschriftungen für Sie.</td></tr>
                  <tr><td><b>Keywords</b></td><td><code>project</code> <code>keyword</code> <code>marketplace</code></td><td><code>project</code> und <code>keyword</code>. Die Spalte <code>marketplace</code> ist optional.</td></tr>
                </tbody>
              </table>
              <p><b>Der Projektname muss in jedem Tab genau gleich geschrieben sein</b> (am besten kopieren): Der Name verbindet die Tabs.</p>`
        },
        {
          id: "combine", q: "Wie werden Produkte und Keywords kombiniert?",
          a: `<p>Jedes Produkt eines Projekts wird mit jedem Keyword dieses Projekts geprüft, und zwar auf dem Marktplatz des Produkts. Beispiel: Ein Projekt mit 3 Produkten und 2 Keywords ergibt 6 Prüfungen. Jedes Produkt und jedes Keyword tragen Sie nur einmal ein. Um ein Keyword nur auf einzelnen Marktplätzen zu verfolgen, nutzen Sie die Spalte <code>marketplace</code> im Tab Keywords (siehe <a href="#/instructions/keywords" data-guide-link="keywords">Neue Keywords hinzufügen</a>).</p>`
        },
        {
          id: "marketplaces", q: "Welche Marktplätze kann ich nutzen?",
          a: `<p><code>ebay</code>, <code>kaufland</code> und <code>temu</code>. <code>otto</code> lässt sich in der Tabelle eintragen, aber Otto blockiert derzeit automatische Suchen, deshalb fehlen Otto-Positionen meist (angezeigt als <span class="chip r-blocked">?</span> oder <b>·</b>), bis eine Lösung gefunden ist. Bitte tragen Sie vorerst keine neuen Otto-Keywords ein.</p>`
        }
      ]
    },
    {
      id: "projects",
      title: "Neues Projekt hinzufügen",
      lead: "Ein Projekt ist eine Produktlinie, die Sie verfolgen möchten, zum Beispiel „KP (Metal Composter)“. Es fasst die Produkte (auf einem oder mehreren Marktplätzen) und die Keywords zusammen, unter denen sie gefunden werden sollen.",
      faqs: [
        {
          id: "project-steps", q: "Schritt für Schritt: Wie füge ich ein neues Projekt hinzu?",
          a: `<ol>
                <li><b>Wählen Sie einen klaren Projektnamen</b> und schreiben Sie ihn überall genau gleich.</li>
                <li><b>Tab Products:</b> eine Zeile pro Produkt mit <code>project</code>, <code>marketplace</code> (<code>ebay</code>, <code>kaufland</code> oder <code>temu</code>), <code>country</code> (<code>DE</code>) und <code>product_id</code> (siehe <a href="#/instructions/products" data-guide-link="products">Wo finde ich die Produkt-ID?</a>). <code>sku</code> und <code>name</code> sind optional, machen das Dashboard aber lesbarer.</li>
                <li><b>Tab Keywords:</b> die Keywords des Projekts, je eine Zeile (<code>project</code>, <code>keyword</code>). Tragen Sie nur Keywords ein, die wichtig sind: Jedes Keyword ist eine kostenpflichtige Abfrage (siehe <a href="#/instructions/keywords" data-guide-link="keywords">Neue Keywords hinzufügen</a>).</li>
                <li><b>Mehrere Marktplätze?</b> Füllen Sie die Spalte <code>marketplace</code> in <b>jeder</b> Produktzeile aus und legen Sie mit der Spalte <code>marketplace</code> im Tab Keywords fest, wo jedes Keyword verfolgt werden soll (nächste Frage).</li>
                <li><b>Optional:</b> Bild, Tags und Notiz zum Projekt auf der Projektseite hinzufügen (siehe <a href="#/instructions/pictures" data-guide-link="pictures">Bilder hinzufügen</a>).</li>
                <li><b>Auf die nächste Aktualisierung warten</b> (meist innerhalb einer Stunde, siehe <a href="#/instructions/sync" data-guide-link="sync">Zeitpunkt der Aktualisierung</a>).</li>
              </ol>
              <p><b>Tipp:</b> Die Schaltfläche <b>+ Projekt erstellen</b> auf der Projektseite erzeugt die Zeilen für Sie, fertig zum Kopieren in die Tabelle.</p>`
        },
        {
          id: "project-multi", q: "Mein Projekt läuft auf mehreren Marktplätzen. Was muss ich ausfüllen?",
          a: `<p>Drei Dinge:</p>
              <ol>
                <li><b>Eine Zeile pro Produkt im Tab Products, jeweils mit eigenem Marktplatz.</b> Dasselbe Produkt auf eBay und auf Temu sind zwei Zeilen, jede mit der Produkt-ID des jeweiligen Marktplatzes.</li>
                <li><b>Derselbe Projektname in allen Zeilen</b> aller Tabs.</li>
                <li><b>Die Spalte <code>marketplace</code> im Tab Keywords</b> für jedes Keyword, das nicht überall laufen soll.</li>
              </ol>
              <table class="guide-table">
                <thead><tr><th><code>keyword</code></th><th><code>marketplace</code></th><th>Verfolgt auf</th></tr></thead>
                <tbody>
                  <tr><td>komposter</td><td><code>temu</code></td><td>nur Temu</td></tr>
                  <tr><td>metallkomposter</td><td><code>temu, kaufland</code></td><td>Temu und Kaufland</td></tr>
                  <tr><td>komposter xxl</td><td><i>(leer)</i></td><td>jeder Marktplatz, auf dem das Projekt ein Produkt hat</td></tr>
                </tbody>
              </table>
              <p>Bedenken Sie: Jeder Marktplatz, auf dem ein Keyword läuft, ist eine eigene kostenpflichtige Abfrage. Lassen Sie die Zelle also nicht aus Gewohnheit leer.</p>`
        },
        {
          id: "project-where", q: "Muss ich das Projekt noch irgendwo anders anmelden?",
          a: `<p>Nein. Sobald die Zeilen in der Tabelle stehen, findet der Tracker das Projekt von selbst und es erscheint auf der Projektseite. Ein neues Projekt zeigt „Wartet auf die erste Prüfung“, bis die ersten Werte da sind.</p>`
        },
        {
          id: "project-remove", q: "Wie entferne ich ein Projekt?",
          a: `<p>Löschen Sie seine Zeilen in den Tabs Products und Keywords. Das Projekt verschwindet aus dem Dashboard. Seine Historie bleibt gespeichert und kommt zurück, wenn Sie die Zeilen wieder eintragen.</p>`
        }
      ]
    },
    {
      id: "keywords",
      title: "Neue Keywords hinzufügen",
      lead: "Keywords verursachen die Kosten. Bitte tragen Sie nur Keywords ein, die Sie wirklich verfolgen möchten.",
      faqs: [
        {
          id: "kw-cost", q: "Warum sollte die Keyword-Liste kurz bleiben?",
          a: `<p><b>Der Tracker wird pro Keyword abgerechnet.</b> Jedes Keyword wird einmal am Tag auf jedem Marktplatz abgefragt, auf dem es verfolgt wird, und jede Abfrage ist eine kostenpflichtige Anfrage. Produkte erhöhen die Kosten für sich genommen nicht, weil alle Produkte eines Projekts in denselben Suchergebnissen gefunden werden. Die Kosten wachsen also mit <b>Keywords × Marktplätze × Tage</b>.</p>
              <ul>
                <li>Tragen Sie Keywords ein, auf die Sie reagieren würden (ein Begriff, mit dem Käufer dieses Produkt wirklich suchen).</li>
                <li>Vermeiden Sie fast gleiche Varianten (Einzahl/Mehrzahl, Wortreihenfolge), außer Sie wissen, dass sie unterschiedlich ranken.</li>
                <li>Entfernen Sie Keywords, die Sie nicht mehr interessieren.</li>
                <li>Nutzen Sie die Spalte <code>marketplace</code>, damit ein Keyword nur dort läuft, wo es zählt.</li>
              </ul>`
        },
        {
          id: "kw-add", q: "Wie füge ich ein Keyword hinzu?",
          a: `<p>Tab Keywords → neue Zeile: <code>project</code> (genau wie im Tab Products), <code>keyword</code> (so, wie ein Käufer es eintippen würde) und bei Bedarf <code>marketplace</code>. Die Historie eines neuen Keywords beginnt am ersten Tag, an dem es geprüft wird.</p>`
        },
        {
          id: "kw-mp", q: "Was trage ich in die Spalte marketplace des Keywords ein?",
          a: `<p>Lassen Sie sie <b>leer</b>, um das Keyword auf jedem Marktplatz zu verfolgen, auf dem das Projekt Produkte hat. Oder tragen Sie einen oder mehrere Marktplätze ein: <code>temu</code>, <code>ebay</code>, <code>kaufland</code> oder eine Liste wie <code>temu, kaufland</code>. Schreiben Sie sie wie gezeigt. Ein falsch geschriebener Name wird gemeldet und ignoriert: Das Keyword wird dann auf diesem Marktplatz nicht verfolgt.</p>`
        },
        {
          id: "kw-remove", q: "Wie höre ich auf, ein Keyword zu verfolgen?",
          a: `<p>Löschen Sie seine Zeile im Tab Keywords. Es verschwindet aus dem Dashboard; seine Historie bleibt erhalten und kommt zurück, wenn Sie es wieder eintragen.</p>`
        },
        {
          id: "kw-many", q: "Gibt es eine Obergrenze für die Zahl der Keywords?",
          a: `<p>Es gibt keine feste Grenze, aber lange Listen dauern länger: Möglicherweise wird nicht alles am selben Tag gelesen, und die Tabelle zeigt <b>·</b> für das, was noch nicht erreicht wurde (siehe <a href="#/instructions/symbols" data-guide-link="symbols">Die Tabelle lesen</a>). Weniger, bessere Keywords liefern zuverlässigere Tageswerte.</p>`
        }
      ]
    },
    {
      id: "products",
      title: "Neue Produkte hinzufügen",
      lead: "Ein Produkt ist ein Angebot, das Sie in den Ergebnissen finden möchten. Tragen Sie es einmal ein, dann wird es für alle Keywords seines Projekts verfolgt.",
      faqs: [
        {
          id: "prod-add", q: "Wie füge ich ein Produkt hinzu?",
          a: `<p>Tab Products → neue Zeile: <code>project</code> (genau wie überall), <code>marketplace</code> (<code>ebay</code>, <code>kaufland</code> oder <code>temu</code>), <code>country</code> (<code>DE</code>), <code>product_id</code> und, wenn Sie möchten, <code>sku</code> und <code>name</code>. Das Produkt wird mit jedem Keyword des Projekts geprüft, das für seinen Marktplatz gilt: An den Keywords müssen Sie nichts ändern.</p>`
        },
        {
          id: "prod-id", q: "Wo finde ich die Produkt-ID?",
          a: `<p>Öffnen Sie <b>Ihr eigenes Angebot</b> auf der Website des Marktplatzes und sehen Sie sich die Adresse an:</p>
              <table class="guide-table">
                <thead><tr><th>Marktplatz</th><th>Die ID ist …</th><th>Beispiel</th></tr></thead>
                <tbody>
                  <tr><td>eBay</td><td>die Artikelnummer nach <code>/itm/</code></td><td><code>ebay.de/itm/<b>187749782152</b></code></td></tr>
                  <tr><td>Kaufland</td><td>die Zahl nach <code>/product/</code></td><td><code>kaufland.de/product/<b>123456789</b>/</code></td></tr>
                  <tr><td>Temu</td><td>die Zahl nach <code>goods_id=</code></td><td><code>temu.com/goods.html?goods_id=<b>609031376741530</b></code></td></tr>
                  <tr><td>Otto</td><td>der Code am Ende der Adresse</td><td><code>otto.de/p/…-<b>S01J20B5IBJ</b>/</code></td></tr>
                </tbody>
              </table>`
        },
        {
          id: "prod-multi", q: "Dasselbe Produkt wird auf mehreren Marktplätzen verkauft.",
          a: `<p>Tragen Sie pro Marktplatz eine Zeile ein, jeweils mit der Produkt-ID dieses Marktplatzes und demselben Projektnamen.</p>`
        },
        {
          id: "prod-new-mp", q: "Ich habe ein Produkt auf einem neuen Marktplatz hinzugefügt. Kostet das mehr?",
          a: `<p>Ja, das kann sein: Die Keywords des Projekts ohne Marktplatz-Einschränkung werden nun auch auf diesem Marktplatz abgefragt. Schränken Sie die Keywords zuerst über ihre Spalte <code>marketplace</code> ein, damit dort nur die wichtigen laufen.</p>`
        },
        {
          id: "prod-remove", q: "Wie entferne ich ein Produkt?",
          a: `<p>Löschen Sie seine Zeile im Tab Products. Es wird nicht mehr verfolgt und verschwindet aus dem Dashboard; seine Historie bleibt erhalten.</p>`
        }
      ]
    },
    {
      id: "symbols",
      title: "Die Tabelle lesen: –, · und ?",
      lead: "Jede Spalte ist ein Tag, jede Zelle zeigt, was die Prüfung ergeben hat. {{LEGEND}}",
      faqs: [
        {
          id: "sym-number", q: "Eine Zahl",
          a: `<p>Die Position Ihres Produkts in den Suchergebnissen des Marktplatzes für dieses Keyword; 1 ist der erste Platz. Die Farbe zeigt den Bereich: von Grün für 1–3 bis Rot für mehr als 100.</p>`
        },
        {
          id: "sym-nf", q: "Was bedeutet „>“ mit einer Zahl (zum Beispiel >24)?",
          a: `<p>Der Tracker hat die ersten N Ergebnisse angesehen (hier 24) und Ihr Produkt war nicht dabei: Es liegt schlechter als N. Das ist ein echtes Ergebnis, kein Fehler.</p>`
        },
        {
          id: "sym-blocked", q: "Was bedeutet ? und wie wird es behoben?",
          a: `<p><span class="chip r-blocked">?</span> bedeutet <b>blockiert</b>: Der Tracker hat es versucht, aber der Marktplatz hat keine brauchbare Ergebnisseite geliefert (Bot-Schutz oder ein vorübergehender Fehler). Es sagt <b>nichts über Ihr Ranking</b>: Es zählt nicht als „verloren“ und fließt nicht in Sichtbarkeit und Durchschnitte ein.</p>
              <p><b>Wie der Tracker damit umgeht.</b> Er versucht es von selbst noch einmal, am selben Tag: Blockierte Keywords werden mehrmals im Lauf des Tages erneut versucht (Temu alle 2 Stunden), und was noch fehlt, ergänzt die nächste stündliche Nachholung. Klappt ein neuer Versuch, wird aus dem ? eine Zahl. Ein ? von einem früheren Tag bleibt, denn eine Position lässt sich nur im Moment der Prüfung lesen.</p>
              <p><b>Was Sie tun können.</b> Normalerweise nichts: Schauen Sie später am selben Tag noch einmal nach. Zeigt dasselbe Produkt oder Keyword mehrere Tage in Folge ?, melden Sie sich über die Schaltfläche „Hilfe“. Bitte löschen Sie Zeilen nicht und tragen sie nicht neu ein: Das hilft nicht, und ein Keyword mit einem guten Wert von heute wird am selben Tag nicht noch einmal gelesen.</p>
              <p>Otto ist derzeit meistens blockiert, deshalb zeigt Otto bei den meisten Keywords ? oder ·.</p>`
        },
        {
          id: "sym-dot", q: "Was bedeutet der kleine Punkt ·?",
          a: `<p><b>·</b> bedeutet <b>an diesem Tag nicht geprüft</b>: Es gibt keinen Wert. Typische Gründe:</p>
              <ul>
                <li>das Keyword oder Produkt wurde später hinzugefügt (seine Historie beginnt am ersten Prüftag);</li>
                <li>die Prüfung hat es noch nicht erreicht (lange Keyword-Listen werden über mehrere Läufe gelesen, besonders bei Temu);</li>
                <li>das Keyword ist auf andere Marktplätze beschränkt;</li>
                <li>ein neues Projekt wartet noch auf seine erste Prüfung.</li>
              </ul>
              <p><b>Was Sie tun können.</b> Meist nichts: Es wird in einem der nächsten Läufe gelesen (siehe <a href="#/instructions/sync" data-guide-link="sync">Zeitpunkt der Aktualisierung</a>). Ist es nach einem Tag noch ein Punkt, prüfen Sie die Tabelle: derselbe Projektname in jedem Tab, ein gültiger Marktplatz und die richtige Produkt-ID.</p>`
        },
        {
          id: "sym-dash", q: "Was bedeutet der Strich –?",
          a: `<p><b>–</b> bedeutet <b>kein Wert</b>. In den Spalten <i>Best</i>, <i>Avg</i> und <i>Found</i> heißt es, dass Ihr Produkt im gewählten Zeitraum gar nicht gefunden wurde. In der Spalte <i>Change</i> heißt es, dass es noch nichts zu vergleichen gibt (eine Veränderung erscheint nach der zweiten Prüfung).</p>
              <p>Die Spalte <i>Change</i> zeigt außerdem ▲ (gestiegen), ▼ (gefallen), = (unverändert), ● new (zum ersten Mal gefunden) und ✕ lost (früher gefunden, jetzt nicht).</p>`
        },
        {
          id: "sym-carried", q: "Eine Zelle zeigt „heute nicht erneut geprüft“.",
          a: `<p>Keywords, bei denen in den letzten Prüfungen nichts von Ihnen gefunden wurde, werden nur einmal pro Woche statt täglich neu geprüft, um Kosten zu sparen. Der Tooltip weist darauf hin.</p>`
        }
      ]
    },
    {
      id: "sync",
      title: "Zeitpunkt der Aktualisierung",
      lead: "Der Tracker läuft von selbst, Sie müssen nichts drücken.",
      faqs: [
        {
          id: "sync-when", q: "Wann läuft er?",
          a: `<ul>
                <li><b>Einmal am Tag eine vollständige Prüfung</b> von allem: geplant um 05:17 UTC (13:17 auf den Philippinen, im Winter 06:17 in Deutschland).</li>
                <li><b>Jede Stunde eine kurze Nachholung</b>, die nur liest, was neu ist (neue Projekte, Produkte und Keywords), und ergänzt, was fehlt.</li>
                <li><b>Blockierte Keywords werden im Lauf des Tages erneut versucht</b> (Temu alle 2 Stunden): Heute blockierte Keywords werden noch einmal versucht.</li>
              </ul>
              <p>Geplante Läufe starten oft verspätet und manchmal wird einer übersprungen, ein Lauf kann sich also um Stunden verschieben. <b>„Zuletzt geprüft“</b> oben zeigt, wann der neueste Wert erfasst wurde. Nach einem Lauf zeigt das Dashboard die neuen Daten innerhalb etwa einer Minute: Laden Sie die Seite neu.</p>`
        },
        {
          id: "sync-new", q: "Ich habe Keywords, Produkte oder ein Projekt hinzugefügt. Wird das automatisch verfolgt?",
          a: `<p>Ja. Google braucht zuerst einige Minuten, um Ihre Änderung in der Tabelle zu veröffentlichen. Die nächste stündliche Nachholung beginnt dann mit der Verfolgung, meist innerhalb etwa einer Stunde; wird eine Stunde übersprungen, übernimmt es die nächste tägliche Prüfung. Bis zum ersten Wert zeigt ein neues Projekt „Wartet auf die erste Prüfung“ und neue Zellen zeigen <b>·</b>.</p>`
        },
        {
          id: "sync-manual", q: "Kann ich selbst eine Aktualisierung starten?",
          a: `<p>Das ist nicht nötig: Der Tracker aktualisiert von selbst (siehe oben). Brauchen Sie dringend eine neue Prüfung, nutzen Sie die Schaltfläche <b>Hilfe</b> und nennen Sie uns das Projekt und die Keywords.</p>`
        },
        {
          id: "sync-missing", q: "Meine Änderung erscheint nicht. Was soll ich prüfen?",
          a: `<ol>
                <li>Ist sie im richtigen Tab und in der richtigen Zeile der Google-Tabelle gespeichert?</li>
                <li>Ist das Projekt in jedem Tab genau gleich geschrieben, der Marktplatz einer von <code>ebay</code>, <code>kaufland</code>, <code>temu</code>, die Produkt-ID richtig und sind die Spaltennamen unverändert?</li>
                <li>Warten Sie auf die nächste stündliche Nachholung (bis zu ein, zwei Stunden) und laden Sie die Seite neu.</li>
                <li>Immer noch nichts? Nutzen Sie die Schaltfläche „Hilfe“ und nennen Sie uns den Projektnamen und was Sie hinzugefügt haben.</li>
              </ol>`
        },
        {
          id: "sync-day", q: "Was zählt als ein „Tag“?",
          a: `<p>Die Tage richten sich nach UTC: Ein neuer Tag beginnt um 08:00 Uhr auf den Philippinen und im Winter um 01:00 Uhr in Deutschland (im Sommer 02:00 Uhr). Ein Keyword, das zu irgendeiner Zeit an diesem Tag gelesen wird, zählt für diesen Tag.</p>`
        }
      ]
    },
    {
      id: "pictures",
      title: "Bilder zu Projekten hinzufügen",
      lead: "Bilder machen die Projektseite übersichtlicher. Sie fügen sie direkt hier im Tracker hinzu: In der Tabelle ist nichts einzutragen.",
      faqs: [
        {
          id: "pic-dashboard", q: "Wie füge ich einem Projekt ein Bild hinzu?",
          a: `<ol>
                <li>Öffnen Sie die <b>Projektseite</b> und das Menü (⋯) der Projektkarte.</li>
                <li>Wählen Sie <b>Bild, Tags &amp; Notiz</b>.</li>
                <li>Wählen Sie ein Bild von Ihrem Computer und klicken Sie auf <b>Bild als … speichern</b>. Der Tracker verkleinert das Bild und speichert es für Sie.</li>
              </ol>
              <p>Ein gespeichertes Bild erscheint nach etwa einer Minute für alle. Im selben Fenster können Sie auch Tags (durch Kommas getrennt) und eine kurze Notiz hinzufügen, die auf der Projektkarte angezeigt wird.</p>`
        },
        {
          id: "pic-missing", q: "Mein Bild wird nicht angezeigt.",
          a: `<ul>
                <li>Warten Sie nach dem Speichern ein bis zwei Minuten und laden Sie die Seite neu.</li>
                <li>Sehr große Bilder laden eventuell nicht: Nehmen Sie ein kleineres.</li>
                <li>Immer noch nichts? Nutzen Sie die Schaltfläche „Hilfe“ und nennen Sie uns den Projektnamen.</li>
              </ul>
              <p>Bis ein Bild funktioniert, zeigt die Karte ein farbiges Symbol.</p>`
        }
      ]
    },
    {
      id: "help",
      title: "Weitere Hilfe nötig?",
      lead: "Wenn etwas unklar ist oder falsch aussieht, senden Sie uns eine Hilfeanfrage.",
      faqs: [
        {
          id: "help-how", q: "Wie bitte ich um Hilfe?",
          a: `<p>Klicken Sie oben rechts auf einer beliebigen Seite auf die Schaltfläche <b>Hilfe</b>. Ein Formular öffnet sich in einem neuen Tab. Nennen Sie uns bitte den Projektnamen, den Marktplatz, das Keyword oder Produkt, was Sie erwartet haben und was Sie sehen, und fügen Sie nach Möglichkeit einen Screenshot an.</p><p>{{HELP}}</p>`
        }
      ]
    }
  ]
};
