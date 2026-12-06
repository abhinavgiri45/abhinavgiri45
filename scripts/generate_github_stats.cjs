const fs = require('fs');

module.exports = async function generateGithubStats({ github, context }) {
  const login = context.repo.owner;
  const { data: merged } = await github.rest.search.issuesAndPullRequests({
    q: `author:${login} type:pr is:merged`,
    per_page: 1,
  });

  const { data } = await github.graphql(`
    query($login: String!) {
      user(login: $login) {
        repositories(first: 100, ownerAffiliations: OWNER, orderBy: {field: PUSHED_AT, direction: DESC}) {
          totalCount
          nodes {
            stargazerCount
            languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name } }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          contributionCalendar {
            totalContributions
            weeks { contributionDays { contributionCount date } }
          }
        }
        issues { totalCount }
      }
    }
  `, { login });

  const user = data.user;
  const repositories = user.repositories.nodes;
  const stars = repositories.reduce((sum, repo) => sum + repo.stargazerCount, 0);
  const calendar = user.contributionsCollection.contributionCalendar;
  const monthMap = new Map();
  for (const week of calendar.weeks) for (const day of week.contributionDays) {
    const month = day.date.slice(0, 7);
    monthMap.set(month, (monthMap.get(month) || 0) + day.contributionCount);
  }
  const months = [...monthMap.entries()].slice(-12);
  const languages = new Map();
  for (const repo of repositories) for (const edge of repo.languages.edges) {
    languages.set(edge.node.name, (languages.get(edge.node.name) || 0) + edge.size);
  }

  const groups = [
    ['Python', ['Python'], '#fbbf24'],
    ['JavaScript / TypeScript', ['JavaScript', 'TypeScript'], '#a78bfa'],
    ['HTML / CSS', ['HTML', 'CSS'], '#38bdf8'],
    ['Shell / Linux', ['Shell'], '#f472b6'],
    ['C++', ['C++'], '#c4b5fd'],
  ].map(([name, keys, color]) => [name, keys.reduce((sum, key) => sum + (languages.get(key) || 0), 0), color]);
  const maxLanguage = Math.max(1, ...groups.map(row => row[1]));
  const maxMonth = Math.max(1, ...months.map(row => row[1]));
  const format = value => Number(value).toLocaleString('en-US');
  const monthLabel = value => new Date(`${value}-01T00:00:00Z`).toLocaleString('en-US', { month: 'short', timeZone: 'UTC' }).toUpperCase();

  const chart = { x: 66, y: 211, width: 670, height: 106 };
  const points = months.map(([month, count], index) => [
    chart.x + index * (chart.width / Math.max(months.length - 1, 1)),
    chart.y + chart.height - (count / maxMonth) * (chart.height - 12),
  ]);
  const trendLine = points.map((point, index) => `${index ? 'L' : 'M'} ${point[0].toFixed(1)} ${point[1].toFixed(1)}`).join(' ');
  const bars = months.map(([month, count], index) => {
    const slot = chart.width / Math.max(months.length, 1);
    const width = Math.max(10, slot * .48);
    const x = chart.x + index * slot + width * .55;
    const height = (count / maxMonth) * (chart.height - 12);
    return `<rect x="${x.toFixed(1)}" y="${(chart.y + chart.height - height).toFixed(1)}" width="${width.toFixed(1)}" height="${height.toFixed(1)}" rx="5" fill="#8b5cf6" opacity=".48"/><text class="month" x="${(x + width/2).toFixed(1)}" y="${chart.y + chart.height + 23}" text-anchor="middle">${monthLabel(month)}</text>`;
  }).join('');
  const languageRows = groups.map(([name, value, color], index) => {
    const y = 217 + index * 31;
    const width = Math.round(238 * value / maxLanguage);
    return `<text class="label" x="805" y="${y+5}">${name}</text><rect x="1015" y="${y-8}" width="238" height="9" rx="4.5" fill="#30204c"/><rect x="1015" y="${y-8}" width="${width}" height="9" rx="4.5" fill="${color}"/><text class="small" x="1260" y="${y+4}" text-anchor="end">${value ? Math.round(value/maxLanguage*100)+'%' : '—'}</text>`;
  }).join('');

  const cards = [
    ['CONTRIBUTIONS', format(calendar.totalContributions), 'past year'],
    ['COMMITS', format(user.contributionsCollection.totalCommitContributions), 'past year'],
    ['MERGED PULL REQUESTS', format(merged.total_count), 'all time'],
    ['STARS EARNED', format(stars), 'owned repos'],
    ['ISSUES OPENED', format(user.issues.totalCount), 'all time'],
  ].map(([title, value, note], index) => {
    const x = 58 + index * 250;
    return `<g><rect x="${x}" y="104" width="230" height="72" rx="13" fill="#1a1030" stroke="#49336c"/><path d="M ${x+15} 106 H ${x+95}" stroke="#c4b5fd" stroke-opacity=".55" stroke-width="2"/><text class="small" x="${x+15}" y="128">${title}</text><text class="value" x="${x+15}" y="157">${value}</text><text class="tiny" x="${x+215}" y="157" text-anchor="end">${note}</text></g>`;
  }).join('');

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="410" viewBox="0 0 1360 410">
    <defs><linearGradient id="wash" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#120b23"/><stop offset=".62" stop-color="#1c1034"/><stop offset="1" stop-color="#0d0818"/></linearGradient><linearGradient id="liquid" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#8b5cf6"/><stop offset="1" stop-color="#c4b5fd"/></linearGradient></defs>
    <style>.title{font:700 22px 'Segoe UI',sans-serif;fill:#f6f0ff;letter-spacing:.5px}.eyebrow{font:600 10px 'Segoe UI',sans-serif;fill:#fbbf24;letter-spacing:2px}.small{font:10px 'Segoe UI',sans-serif;fill:#b9a9d4}.tiny{font:8px 'Segoe UI',sans-serif;fill:#8d7ba8}.value{font:700 21px 'Segoe UI',sans-serif;fill:#f6f0ff}.label{font:10px 'Segoe UI',sans-serif;fill:#ded3f1}.month{font:8px 'Segoe UI',sans-serif;fill:#8d7ba8}.section{font:600 11px 'Segoe UI',sans-serif;fill:#c4b5fd;letter-spacing:1.1px}</style>
    <rect width="1360" height="410" rx="19" fill="url(#wash)" stroke="#7657a7" stroke-opacity=".8"/><text class="eyebrow" x="58" y="42">ABHINAV GIRI  /  LIVE SNAPSHOT</text><text class="title" x="58" y="76">GitHub stats &amp; graphs</text>
    ${cards}
    <text class="section" x="60" y="202">CONTRIBUTIONS BY MONTH  ·  LAST 12 MONTHS</text><line x1="60" y1="${chart.y+chart.height}" x2="755" y2="${chart.y+chart.height}" stroke="#49336c"/>${bars}<path d="${trendLine}" fill="none" stroke="url(#liquid)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>${points.map(point => `<circle cx="${point[0].toFixed(1)}" cy="${point[1].toFixed(1)}" r="3.2" fill="#fbbf24"/>`).join('')}
    <text class="section" x="805" y="202">LANGUAGES BY REPOSITORY SIZE</text>${languageRows}
    <path d="M 62 366 C 180 354 233 373 332 363 S 508 353 640 368" fill="none" stroke="#8b5cf6" stroke-opacity=".35" stroke-width="1.5"/><circle cx="640" cy="368" r="3" fill="#fbbf24"/><text class="tiny" x="805" y="373">Live from GitHub  ·  refreshed every six hours</text>
  </svg>`;

  fs.mkdirSync('dist', { recursive: true });
  fs.writeFileSync('dist/github-stats.svg', svg);
};
