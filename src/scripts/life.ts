// Keep this imported browser entry point out of the global script scope.
export {};

function initLifeMail() {
  const link = document.querySelector<HTMLAnchorElement>('#life-mail');
  if (!link || link.textContent) return;
  const address = ['mailbox', ['ninjaruss', 'net'].join('.')].join('@');
  link.textContent = 'Email me';
  link.href = `mailto:${address}`;
  link.hidden = false;
}

initLifeMail();
document.addEventListener('astro:page-load', initLifeMail);
