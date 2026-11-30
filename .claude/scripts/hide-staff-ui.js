// Hides the UI that only Codacy staff see, so screenshots show what a customer sees.
// Run it in the page with Claude in Chrome's javascript_tool right before capturing, after the
// page has loaded and after any navigation (a new page renders the elements again).
//
// Staff-only UI in codacy-spa is wrapped in CodacyAdministratorContent (user.isAdmin):
//   - the Admin link in the top bar, and the divider after it (RightNavbarElements.tsx)
//   - "Open in Admin panel" on commit and pull request pages (CommitHeader, PullRequestHeader)
// If codacy-spa adds more, add them here: search it for CodacyAdministratorContent and isAdmin.
//
// Returns what it hid and any link to /admin still visible; that list must be empty.
(() => {
  const hidden = [];
  const hide = (element, label) => {
    if (element && element.style.display !== 'none') {
      element.style.display = 'none';
      hidden.push(label);
    }
  };

  const adminLink = document.getElementById('admin-navigate');
  if (adminLink) {
    let item = adminLink;
    while (item.parentElement && item.parentElement.tagName !== 'NAV') item = item.parentElement;
    hide(item, 'Admin link');
    hide(item.nextElementSibling, 'divider after Admin');
  }
  document.querySelectorAll('#open-in-admin-panel-link').forEach((link) => hide(link, 'Open in Admin panel'));

  const stillVisible = [...document.querySelectorAll('a[href*="/admin"]')]
    .filter((link) => link.offsetParent)
    .map((link) => link.innerText.trim());
  return JSON.stringify({ hidden, stillVisible });
})();
