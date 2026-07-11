<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="html" indent="yes" encoding="UTF-8"/>

  <xsl:template match="/">
    <html lang="en">
      <head>
        <meta charset="UTF-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
        <title>Movies &amp; TV Shows Archive</title>
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"/>
        <style>
          body { background-color: #0d0d0d; color: #e0e0e0; }
          .navbar-brand span { color: #c0392b; }
          .section-title { border-left: 4px solid #c0392b; padding-left: .75rem; margin: 2rem 0 1rem; font-weight: 700; }
          .table { color: #ddd; }
          .table thead { background-color: #1f1f1f; color: #aaa; font-size: .8rem; text-transform: uppercase; letter-spacing: .06em; }
          .table tbody tr { background-color: #141414; border-bottom: 1px solid #2a2a2a; }
          .table tbody tr:hover { background-color: #1e1e1e; }
          .badge-genre { font-size: .7rem; padding: 3px 9px; border-radius: 12px; background: #c0392b; color: #fff; font-weight: 600; }
          .rating { font-weight: 700; color: #f39c12; }
          .stat-card { background: #1a1a1a; border: 1px solid #2e2e2e; border-radius: 10px; padding: 1.2rem 1.6rem; }
          .stat-card .value { font-size: 2rem; font-weight: 800; color: #c0392b; }
          .stat-card .label { font-size: .8rem; color: #888; text-transform: uppercase; letter-spacing: .05em; }
          footer { border-top: 1px solid #1f1f1f; margin-top: 3rem; padding: 1.5rem 0; color: #555; font-size: .8rem; text-align: center; }
          #controlPanel { background: #161616; border: 1px solid #2a2a2a; border-radius: 12px; padding: 1.4rem 1.6rem; margin-bottom: 2rem; }
          #controlPanel label { font-size: .75rem; color: #888; text-transform: uppercase; letter-spacing: .05em; margin-bottom: 3px; display: block; }
          #controlPanel input, #controlPanel select { background: #0d0d0d; border: 1px solid #333; color: #ddd; border-radius: 6px; padding: 5px 10px; width: 100%; font-size: .85rem; }
          #controlPanel input:focus, #controlPanel select:focus { outline: none; border-color: #c0392b; }
          .scope-btn { background: #1f1f1f; border: 1px solid #333; color: #aaa; padding: 5px 14px; border-radius: 20px; cursor: pointer; font-size: .8rem; margin-right: 4px; }
          .scope-btn.active { background: #c0392b; border-color: #c0392b; color: #fff; font-weight: 600; }
          .th-sort { cursor: pointer; user-select: none; }
          .th-sort:hover { color: #f39c12; }
          .th-sort .sort-indicator { font-size: .7rem; margin-left: 3px; color: #c0392b; }
          .clickable-row { cursor: pointer; }
          .clickable-row.row-active { outline: 1px solid #c0392b; background-color: #252525 !important; }
          .cast-inline-row td { padding: 0 !important; border: 0 !important; }
          .cast-inline-box { margin: .35rem 0 .85rem; padding: .9rem 1rem; background: #181818; border: 1px solid #2b2b2b; border-radius: 10px; }
          .cast-inline-meta { font-size: .84rem; color: #a9a9a9; margin-bottom: .35rem; }
          .cast-inline-box ul { margin: .45rem 0 0 1.1rem; color: #ddd; }
          .cast-inline-box li { margin-bottom: .2rem; }
        </style>
      </head>
      <body>
        <nav class="navbar navbar-dark" style="background:#111;border-bottom:1px solid #1f1f1f">
          <div class="container">
            <span class="navbar-brand fw-bold fs-5">
              &#127914; <span>Movies &amp; TV Shows</span> Archive
            </span>
            <a href="/" class="btn btn-sm btn-outline-danger">&#8592; Home</a>
          </div>
        </nav>

        <div class="container py-4">

          <!-- Stats row -->
          <div class="row g-3 mb-4">
            <div class="col-sm-4">
              <div class="stat-card">
                <div class="value"><xsl:value-of select="count(videoCatalog/movies/movie)"/></div>
                <div class="label">Movies</div>
              </div>
            </div>
            <div class="col-sm-4">
              <div class="stat-card">
                <div class="value"><xsl:value-of select="count(videoCatalog/series/tvShow)"/></div>
                <div class="label">TV Shows</div>
              </div>
            </div>
            <div class="col-sm-4">
              <div class="stat-card">
                <div class="value">
                  <xsl:value-of select="count(videoCatalog/movies/movie) + count(videoCatalog/series/tvShow)"/>
                </div>
                <div class="label">Total Entries</div>
              </div>
            </div>
          </div>

          <!-- Filter / Sort control panel -->
          <div id="controlPanel">
            <div class="d-flex align-items-center mb-3 gap-2 flex-wrap">
              <span style="font-size:.8rem;color:#888;text-transform:uppercase;letter-spacing:.05em;margin-right:6px">Scope:</span>
              <button class="scope-btn active" data-scope="all" onclick="setScope(this)">All</button>
              <button class="scope-btn" data-scope="movies" onclick="setScope(this)">Movies</button>
              <button class="scope-btn" data-scope="shows" onclick="setScope(this)">TV Shows</button>
            </div>

            <div class="row g-2 mb-3">
              <div class="col-sm-4 col-lg-2">
                <label for="fTitle">Title</label>
                <input id="fTitle" type="text" placeholder="contains..."/>
              </div>
              <div class="col-sm-4 col-lg-2">
                <label for="fLang">Language</label>
                <input id="fLang" type="text" placeholder="contains..."/>
              </div>
              <div class="col-sm-4 col-lg-2">
                <label for="fGenre">Genre</label>
                <input id="fGenre" type="text" placeholder="contains..."/>
              </div>
              <div id="colCountry" class="col-sm-4 col-lg-2">
                <label for="fCountry">Country</label>
                <input id="fCountry" type="text" placeholder="contains..."/>
              </div>
              <div id="colSeasons" class="col-sm-4 col-lg-2">
                <label>Seasons range</label>
                <div class="d-flex gap-1">
                  <input id="fSeasonsMin" type="number" placeholder="min" style="width:50%"/>
                  <input id="fSeasonsMax" type="number" placeholder="max" style="width:50%"/>
                </div>
              </div>
              <div class="col-sm-4 col-lg-2">
                <label>Year range</label>
                <div class="d-flex gap-1">
                  <input id="fYearMin" type="number" placeholder="min" style="width:50%"/>
                  <input id="fYearMax" type="number" placeholder="max" style="width:50%"/>
                </div>
              </div>
              <div class="col-sm-4 col-lg-2">
                <label>IMDb range</label>
                <div class="d-flex gap-1">
                  <input id="fImdbMin" type="number" step="0.1" placeholder="min" style="width:50%"/>
                  <input id="fImdbMax" type="number" step="0.1" placeholder="max" style="width:50%"/>
                </div>
              </div>
            </div>

            <div class="d-flex flex-wrap gap-2 align-items-center">
              <button class="btn btn-sm btn-danger" onclick="applyFilters()">&#128269; Apply</button>
              <button class="btn btn-sm btn-outline-secondary" onclick="resetAll()">&#10006; Reset</button>
              <small class="text-muted ms-2">Tip: Click table headers to sort (Desc/Asc toggle).</small>
            </div>
          </div>

          <!-- Movies table -->
          <div id="sectionMovies">
          <h4 class="section-title">&#127916; Movies</h4>
          <div class="table-responsive mb-5">
            <table id="tblMovies" class="table table-borderless align-middle">
              <thead>
                <tr>
                  <th>ID</th>
                  <th class="th-sort" data-target="tbodyMovies" data-field="title" onclick="sortByHeader(this)">Title <span class="sort-indicator"></span></th>
                  <th class="th-sort" data-target="tbodyMovies" data-field="language" onclick="sortByHeader(this)">Language <span class="sort-indicator"></span></th>
                  <th class="th-sort" data-target="tbodyMovies" data-field="genre" onclick="sortByHeader(this)">Genre <span class="sort-indicator"></span></th>
                  <th class="th-sort" data-target="tbodyMovies" data-field="year" onclick="sortByHeader(this)">Year <span class="sort-indicator"></span></th>
                  <th class="th-sort" data-target="tbodyMovies" data-field="country" onclick="sortByHeader(this)">Country <span class="sort-indicator"></span></th>
                  <th class="th-sort" data-target="tbodyMovies" data-field="imdb" onclick="sortByHeader(this)">IMDb <span class="sort-indicator"></span></th>
                </tr>
              </thead>
              <tbody id="tbodyMovies">
                <xsl:for-each select="videoCatalog/movies/movie">
                  <xsl:sort select="imdbRating" data-type="number" order="descending"/>
                  <tr class="row-movie clickable-row" onclick="showCast(this)">
                    <xsl:attribute name="data-title"><xsl:value-of select="title"/></xsl:attribute>
                    <xsl:attribute name="data-language"><xsl:value-of select="originalLanguage"/></xsl:attribute>
                    <xsl:attribute name="data-genre"><xsl:value-of select="genre"/></xsl:attribute>
                    <xsl:attribute name="data-year"><xsl:value-of select="releaseYear"/></xsl:attribute>
                    <xsl:attribute name="data-country"><xsl:value-of select="country"/></xsl:attribute>
                    <xsl:attribute name="data-imdb"><xsl:value-of select="imdbRating"/></xsl:attribute>
                    <xsl:attribute name="data-cast-top2">
                      <xsl:for-each select="cast/actor[position() &lt;= 2]">
                        <xsl:if test="position() &gt; 1">, </xsl:if>
                        <xsl:value-of select="name"/>
                      </xsl:for-each>
                    </xsl:attribute>
                    <xsl:attribute name="data-cast-all">
                      <xsl:for-each select="cast/actor">
                        <xsl:if test="position() &gt; 1">||</xsl:if>
                        <xsl:value-of select="concat(name, ' (', role, ')')"/>
                      </xsl:for-each>
                    </xsl:attribute>
                    <xsl:attribute name="data-idx"><xsl:value-of select="position()"/></xsl:attribute>
                    <td><small class="text-muted"><xsl:value-of select="@id"/></small></td>
                    <td class="fw-semibold"><xsl:value-of select="title"/></td>
                    <td><xsl:value-of select="originalLanguage"/></td>
                    <td><span class="badge-genre"><xsl:value-of select="genre"/></span></td>
                    <td><xsl:value-of select="releaseYear"/></td>
                    <td><xsl:value-of select="country"/></td>
                    <td><span class="rating">&#11088; <xsl:value-of select="imdbRating"/></span></td>
                  </tr>
                </xsl:for-each>
              </tbody>
            </table>
          </div>
          </div>

          <!-- TV Shows table -->
          <div id="sectionShows">
          <h4 class="section-title">&#128250; TV Shows</h4>
          <div class="table-responsive">
            <table id="tblShows" class="table table-borderless align-middle">
              <thead>
                <tr>
                  <th>ID</th>
                  <th class="th-sort" data-target="tbodyShows" data-field="title" onclick="sortByHeader(this)">Title <span class="sort-indicator"></span></th>
                  <th class="th-sort" data-target="tbodyShows" data-field="language" onclick="sortByHeader(this)">Language <span class="sort-indicator"></span></th>
                  <th class="th-sort" data-target="tbodyShows" data-field="genre" onclick="sortByHeader(this)">Genre <span class="sort-indicator"></span></th>
                  <th class="th-sort" data-target="tbodyShows" data-field="year" onclick="sortByHeader(this)">Year <span class="sort-indicator"></span></th>
                  <th class="th-sort" data-target="tbodyShows" data-field="seasons" onclick="sortByHeader(this)">Seasons <span class="sort-indicator"></span></th>
                  <th class="th-sort" data-target="tbodyShows" data-field="imdb" onclick="sortByHeader(this)">IMDb <span class="sort-indicator"></span></th>
                </tr>
              </thead>
              <tbody id="tbodyShows">
                <xsl:for-each select="videoCatalog/series/tvShow">
                  <xsl:sort select="imdbRating" data-type="number" order="descending"/>
                  <tr class="row-show clickable-row" onclick="showCast(this)">
                    <xsl:attribute name="data-title"><xsl:value-of select="title"/></xsl:attribute>
                    <xsl:attribute name="data-language"><xsl:value-of select="originalLanguage"/></xsl:attribute>
                    <xsl:attribute name="data-genre"><xsl:value-of select="genre"/></xsl:attribute>
                    <xsl:attribute name="data-year"><xsl:value-of select="releaseYear"/></xsl:attribute>
                    <xsl:attribute name="data-country"><xsl:value-of select="country"/></xsl:attribute>
                    <xsl:attribute name="data-seasons"><xsl:value-of select="count(seasons/season)"/></xsl:attribute>
                    <xsl:attribute name="data-imdb"><xsl:value-of select="imdbRating"/></xsl:attribute>
                    <xsl:attribute name="data-cast-top2">
                      <xsl:for-each select="cast/actor[position() &lt;= 2]">
                        <xsl:if test="position() &gt; 1">, </xsl:if>
                        <xsl:value-of select="name"/>
                      </xsl:for-each>
                    </xsl:attribute>
                    <xsl:attribute name="data-cast-all">
                      <xsl:for-each select="cast/actor">
                        <xsl:if test="position() &gt; 1">||</xsl:if>
                        <xsl:value-of select="concat(name, ' (', role, ')')"/>
                      </xsl:for-each>
                    </xsl:attribute>
                    <xsl:attribute name="data-idx"><xsl:value-of select="position()"/></xsl:attribute>
                    <td><small class="text-muted"><xsl:value-of select="@id"/></small></td>
                    <td class="fw-semibold"><xsl:value-of select="title"/></td>
                    <td><xsl:value-of select="originalLanguage"/></td>
                    <td><span class="badge-genre"><xsl:value-of select="genre"/></span></td>
                    <td><xsl:value-of select="releaseYear"/></td>
                    <td>
                      <span class="badge bg-secondary">
                        <xsl:value-of select="count(seasons/season)"/> seasons
                      </span>
                    </td>
                    <td><span class="rating">&#11088; <xsl:value-of select="imdbRating"/></span></td>
                  </tr>
                </xsl:for-each>
              </tbody>
            </table>
          </div>
          </div>

        </div>

        <footer>
          155-8056 XML and Web Services &#8212; XSLT-generated report &#8212; FastAPI + lxml
        </footer>

        <script><![CDATA[
          var currentScope = 'all';
          var inlineCastRow = null;
          var sortState = {
            tbodyMovies: { field: null, order: 'desc' },
            tbodyShows: { field: null, order: 'desc' }
          };

          function setScope(btn) {
            document.querySelectorAll('.scope-btn').forEach(function(b) { b.classList.remove('active'); });
            btn.classList.add('active');
            currentScope = btn.getAttribute('data-scope');
            var showMovies = (currentScope === 'all' || currentScope === 'movies');
            var showShows  = (currentScope === 'all' || currentScope === 'shows');
            document.getElementById('sectionMovies').style.display = showMovies ? '' : 'none';
            document.getElementById('sectionShows').style.display  = showShows  ? '' : 'none';

            // Scope-specific filter columns:
            //   - Movies scope  -> country filter only
            //   - Shows scope   -> seasons filter only
            //   - All scope     -> neither (only common attributes)
            var showCountryCol = (currentScope === 'movies');
            var showSeasonsCol = (currentScope === 'shows');
            document.getElementById('colCountry').style.display = showCountryCol ? '' : 'none';
            document.getElementById('colSeasons').style.display = showSeasonsCol ? '' : 'none';

            // Clear hidden filter values so they don't silently filter
            if (!showCountryCol) document.getElementById('fCountry').value = '';
            if (!showSeasonsCol) {
              document.getElementById('fSeasonsMin').value = '';
              document.getElementById('fSeasonsMax').value = '';
            }

          }

          function getVal(id) { return document.getElementById(id).value.trim().toLowerCase(); }

          function closeInlineCast(ev) {
            if (ev) ev.stopPropagation();
            if (inlineCastRow && inlineCastRow.parentNode) inlineCastRow.parentNode.removeChild(inlineCastRow);
            inlineCastRow = null;
            document.querySelectorAll('.clickable-row').forEach(function(r) { r.classList.remove('row-active'); });
          }

          function showCast(row) {
            if (inlineCastRow && inlineCastRow.previousElementSibling === row) {
              closeInlineCast();
              return;
            }

            closeInlineCast();
            row.classList.add('row-active');

            var d = row.dataset;
            var people = (d.castAll || '').split('||').filter(function(p) { return p; });

            var tr = document.createElement('tr');
            tr.className = 'cast-inline-row';
            var td = document.createElement('td');
            td.colSpan = row.children.length;

            var box = document.createElement('div');
            box.className = 'cast-inline-box';

            var title = document.createElement('div');
            title.className = 'fw-semibold';
            title.textContent = 'Cast Details: ' + d.title + ' (' + d.year + ')';

            var top2 = document.createElement('div');
            top2.className = 'cast-inline-meta';
            top2.textContent = 'Top Cast (First 2): ' + (d.castTop2 || '-');

            var closeBtn = document.createElement('button');
            closeBtn.type = 'button';
            closeBtn.className = 'btn btn-sm btn-outline-secondary mt-1';
            closeBtn.textContent = 'Close';
            closeBtn.onclick = closeInlineCast;

            var list = document.createElement('ul');
            people.forEach(function(p) {
              var li = document.createElement('li');
              li.textContent = p;
              list.appendChild(li);
            });

            box.appendChild(title);
            box.appendChild(top2);
            box.appendChild(closeBtn);
            box.appendChild(list);
            td.appendChild(box);
            tr.appendChild(td);

            row.parentNode.insertBefore(tr, row.nextSibling);
            inlineCastRow = tr;
          }

          function rowPasses(row) {
            var title   = getVal('fTitle');
            var lang    = getVal('fLang');
            var genre   = getVal('fGenre');
            var country = getVal('fCountry');
            var yearMin = document.getElementById('fYearMin').value;
            var yearMax = document.getElementById('fYearMax').value;
            var imdbMin = document.getElementById('fImdbMin').value;
            var imdbMax = document.getElementById('fImdbMax').value;
            var seasonsMin = document.getElementById('fSeasonsMin').value;
            var seasonsMax = document.getElementById('fSeasonsMax').value;

            var d = row.dataset;
            if (title   && d.title.toLowerCase().indexOf(title)     === -1) return false;
            if (lang    && d.language.toLowerCase().indexOf(lang)    === -1) return false;
            if (genre   && d.genre.toLowerCase().indexOf(genre)      === -1) return false;
            if (country && d.country && d.country.toLowerCase().indexOf(country) === -1) return false;
            var yr = parseFloat(d.year);
            var im = parseFloat(d.imdb);
            if (yearMin !== '' && yr < parseFloat(yearMin)) return false;
            if (yearMax !== '' && yr > parseFloat(yearMax)) return false;
            if (imdbMin !== '' && im < parseFloat(imdbMin)) return false;
            if (imdbMax !== '' && im > parseFloat(imdbMax)) return false;
            if (d.seasons !== undefined) {
              var se = parseFloat(d.seasons);
              if (seasonsMin !== '' && se < parseFloat(seasonsMin)) return false;
              if (seasonsMax !== '' && se > parseFloat(seasonsMax)) return false;
            }
            return true;
          }

          function filterTbody(tbodyId) {
            closeInlineCast();
            var rows = document.getElementById(tbodyId).querySelectorAll('tr[data-idx]');
            rows.forEach(function(r) { r.style.display = rowPasses(r) ? '' : 'none'; });
          }

          function applyFilters() {
            if (currentScope === 'all' || currentScope === 'movies') filterTbody('tbodyMovies');
            if (currentScope === 'all' || currentScope === 'shows')  filterTbody('tbodyShows');
          }

          function sortTbody(tbodyId, field, order) {
            closeInlineCast();
            var tbody = document.getElementById(tbodyId);
            var rows  = Array.prototype.slice.call(tbody.querySelectorAll('tr[data-idx]'));
            rows.sort(function(a, b) {
              var av = a.dataset[field] || '';
              var bv = b.dataset[field] || '';
              var numeric = (field === 'year' || field === 'imdb' || field === 'seasons');
              if (numeric) { av = parseFloat(av) || 0; bv = parseFloat(bv) || 0; }
              else         { av = av.toLowerCase(); bv = bv.toLowerCase(); }
              if (av < bv) return order === 'asc' ? -1 : 1;
              if (av > bv) return order === 'asc' ? 1  : -1;
              return 0;
            });
            rows.forEach(function(r) { tbody.appendChild(r); });
          }

          function refreshSortIndicators(tbodyId) {
            document.querySelectorAll('.th-sort[data-target="' + tbodyId + '"]').forEach(function(th) {
              var ind = th.querySelector('.sort-indicator');
              if (!ind) return;
              if (th.dataset.field === sortState[tbodyId].field) {
                ind.textContent = sortState[tbodyId].order === 'asc' ? '▲' : '▼';
              } else {
                ind.textContent = '';
              }
            });
          }

          function sortByHeader(th) {
            var tbodyId = th.dataset.target;
            var field = th.dataset.field;
            var st = sortState[tbodyId];
            if (st.field === field) st.order = (st.order === 'desc') ? 'asc' : 'desc';
            else {
              st.field = field;
              st.order = 'desc';
            }
            sortTbody(tbodyId, st.field, st.order);
            refreshSortIndicators(tbodyId);
          }

          function resetTbody(tbodyId) {
            closeInlineCast();
            var tbody = document.getElementById(tbodyId);
            var rows  = Array.prototype.slice.call(tbody.querySelectorAll('tr[data-idx]'));
            rows.forEach(function(r) { r.style.display = ''; });
            rows.sort(function(a, b) { return parseInt(a.dataset.idx) - parseInt(b.dataset.idx); });
            rows.forEach(function(r) { tbody.appendChild(r); });
          }

          function resetAll() {
            ['fTitle','fLang','fGenre','fCountry','fSeasonsMin','fSeasonsMax','fYearMin','fYearMax','fImdbMin','fImdbMax'].forEach(function(id) {
              document.getElementById(id).value = '';
            });
            resetTbody('tbodyMovies');
            resetTbody('tbodyShows');
            sortState.tbodyMovies = { field: null, order: 'desc' };
            sortState.tbodyShows = { field: null, order: 'desc' };
            refreshSortIndicators('tbodyMovies');
            refreshSortIndicators('tbodyShows');
            setScope(document.querySelector('.scope-btn[data-scope="all"]'));
            closeInlineCast();
          }

          // Initial scope application (hides Country & Seasons filters for "All")
          document.addEventListener('DOMContentLoaded', function() {
            setScope(document.querySelector('.scope-btn[data-scope="all"]'));
          });
        ]]></script>
      </body>
    </html>
  </xsl:template>
</xsl:stylesheet>
