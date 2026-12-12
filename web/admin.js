const form = document.querySelector('#publicationForm');
const list = document.querySelector('#publicationList');
const emptyState = document.querySelector('#emptyState');
const statusText = document.querySelector('#statusText');
const modeBanner = document.querySelector('#modeBanner');
const submitButton = document.querySelector('#submitButton');
const formError = document.querySelector('#formError');
const publishAtInput = document.querySelector('#publishAtInput');
const platformInput = document.querySelector('#platformInput');
const titleInput = document.querySelector('#titleInput');
const titleLabel = document.querySelector('#titleLabel');
const stoppedToggle = document.querySelector('#stoppedToggle');
let platformsState = { instagramConfigured: false };
let publicationItems = [];
let showStopped = false;
const statusLabels = {
  queued: 'В очереди',
  publishing: 'Публикуется',
  published: 'Опубликовано',
  simulated: 'Проверено в тестовом режиме',
  failed: 'Ошибка',
  paused: 'Остановлено',
};
const platformLabels = { youtube: 'YouTube', instagram: 'Instagram' };

function escapeHtml(value) {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function localDateTime(date) {
  const pad = (value) => String(value).padStart(2, '0');
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

function formatDate(value) {
  return new Intl.DateTimeFormat('ru-RU', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value));
}

function parseTags(value) {
  try {
    const parsed = JSON.parse(value || '[]');
    return Array.isArray(parsed) ? parsed : [];
  } catch (_) {
    return [];
  }
}

function setDefaultDate() {
  const next = new Date();
  next.setDate(next.getDate() + 1);
  next.setHours(19, 0, 0, 0);
  publishAtInput.value = localDateTime(next);
  publishAtInput.min = localDateTime(new Date());
}

function updatePlatformFields() {
  const isYouTube = platformInput.value === 'youtube';
  titleInput.required = isYouTube;
  titleLabel.textContent = isYouTube ? 'Заголовок' : 'Название для админки (необязательно)';
}

function render(items) {
  const stoppedCount = items.filter((item) => item.status === 'paused').length;
  const visibleItems = showStopped ? items : items.filter((item) => item.status !== 'paused');
  stoppedToggle.hidden = stoppedCount === 0;
  stoppedToggle.textContent = showStopped
    ? `Скрыть остановленные (${stoppedCount})`
    : `Показать остановленные (${stoppedCount})`;
  list.innerHTML = visibleItems.map((item) => {
    const canRetry = item.status === 'failed' || item.status === 'simulated';
    const canReschedule = ['queued','simulated','failed'].includes(item.status);
    const isPausedInstagram = item.platform === 'instagram'
      && item.status === 'queued'
      && !platformsState.instagramConfigured;
    const tags = parseTags(item.tags_json);
    return `
      <article class="publication-card">
        <div class="publication-card-top">
          <div>
            <span class="platform-pill">${platformLabels[item.platform] || escapeHtml(item.platform)}</span>
            <h3>${escapeHtml(item.title || 'Без заголовка')}</h3>
          </div>
          <span class="publication-status ${escapeHtml(item.status)}">${(isPausedInstagram ? 'Ожидает подключения' : (statusLabels[item.status] || escapeHtml(item.status)))}</span>
        </div>
        <time datetime="${escapeHtml(item.publish_at)}">${formatDate(item.publish_at)}</time>
        ${item.description ? `<p>${escapeHtml(item.description)}</p>` : ''}
        ${tags.length ? `<div class="tags">${tags.map((tag) => `<span class="tag">${escapeHtml(tag)}</span>`).join('')}</div>` : ''}
        ${item.last_error ? `<p class="publication-error">${escapeHtml(item.last_error)}</p>` : ''}
        <div class="publication-footer">
          <small>Попыток: ${Number(item.attempts || 0)}</small>
          ${item.external_url ? `<a href="${escapeHtml(item.external_url)}" target="_blank" rel="noopener">Открыть ролик</a>` : ''}
          <a href="/api/admin/publications/${Number(item.id)}/video" download>Скачать MP4</a>
          ${canRetry ? `<button class="story-action" type="button" data-retry="${Number(item.id)}">Повторить</button>` : ''}
          ${canReschedule ? `<div class="schedule-actions">
            <input type="datetime-local" value="${localDateTime(new Date(item.publish_at))}" aria-label="Новое время публикации" data-schedule-input="${Number(item.id)}">
            <button class="story-action" type="button" data-reschedule="${Number(item.id)}">Перенести</button>
            <button class="story-action" type="button" data-publish-now="${Number(item.id)}">Сейчас</button>
          </div>` : ''}
        </div>
      </article>`;
  }).join('');
  emptyState.hidden = visibleItems.length > 0;

  const count = (status) => items.filter((item) => item.status === status).length;
  document.querySelector('#queuedCount').textContent = String(count('queued') + count('publishing'));
  document.querySelector('#publishedCount').textContent = String(count('published'));
  document.querySelector('#failedCount').textContent = String(count('failed'));
  const next = items.find((item) => item.status === 'queued' || item.status === 'publishing');
  document.querySelector('#nextPublication').textContent = next
    ? `${formatDate(next.publish_at)} · ${platformLabels[next.platform] || next.platform}`
    : 'Очередь пуста';
}

async function loadPublications() {
  statusText.textContent = 'Загружаем…';
  const response = await fetch('/api/admin/publications?limit=100', { cache: 'no-store' });
  if (response.status === 401) {
    statusText.textContent = 'Требуется вход';
    return;
  }
  if (!response.ok) throw new Error('Не удалось получить очередь');
  const data = await response.json();
  const items = data.items || [];
  platformsState = data;
  publicationItems = items;
  for (const option of platformInput.options) {
    option.disabled = !data[option.value + 'Configured'];
    option.textContent = (option.value === 'youtube' ? 'YouTube Shorts' : 'Instagram Reels')
      + (option.disabled ? ' · не подключено' : '');
  }
  if (platformInput.selectedOptions[0]?.disabled) {
    platformInput.value = [...platformInput.options].find(o => !o.disabled)?.value || '';
  }
  submitButton.disabled = !platformInput.value;
  updatePlatformFields();
  render(publicationItems);
  modeBanner.className = `mode-banner ${data.dryRun ? 'dry-run' : 'live'}`;
  modeBanner.textContent = data.dryRun
    ? 'Тестовый режим включён: очередь работает, но ролики пока не отправляются в соцсети.'

    : 'Включена реальная публикация';
  statusText.textContent = 'Последние записи · ' + items.length;
}
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  formError.textContent = '';
  const localValue = publishAtInput.value;
  const publishDate = new Date(localValue);
  if (!localValue || Number.isNaN(publishDate.getTime())) {
    formError.textContent = 'Укажите корректное время публикации.';
    return;
  }
  const data = new FormData(form);
  data.delete('publishAtLocal');
  data.set('publishAt', publishDate.toISOString());
  submitButton.disabled = true;
  submitButton.textContent = 'Загружаем…';
  try {
    const response = await fetch('/api/admin/publications', { method: 'POST', body: data });
    const result = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(result.detail || 'Не удалось добавить публикацию');
    form.reset();
    setDefaultDate();
    await loadPublications();
    updatePlatformFields();
    statusText.textContent = 'Ролик добавлен в очередь';
  } catch (error) {
    formError.textContent = error.message;
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = 'Добавить в очередь';
  }
});

platformInput.addEventListener('change', updatePlatformFields);
stoppedToggle.addEventListener('click', () => {
  showStopped = !showStopped;
  render(publicationItems);
});

list.addEventListener('click', async (event) => {
  const button = event.target.closest('[data-retry], [data-reschedule], [data-publish-now]');
  if (!button) return;
  button.disabled = true;
  try {
    let response;
    if (button.dataset.retry) {
      response = await fetch(`/api/admin/publications/${button.dataset.retry}/retry`, { method: 'POST' });
      if (!response.ok) throw new Error('Не удалось вернуть публикацию в очередь');
    } else {
      const itemId = button.dataset.reschedule || button.dataset.publishNow;
      const input = list.querySelector(`[data-schedule-input="${itemId}"]`);
      const publishDate = button.dataset.publishNow ? new Date() : new Date(input.value);
      if (Number.isNaN(publishDate.getTime())) throw new Error('Укажите корректную дату');
      if (button.dataset.publishNow && !window.confirm('Отправить публикацию в работу прямо сейчас?')) {
        button.disabled = false;
        return;
      }
      response = await fetch(`/api/admin/publications/${itemId}/reschedule`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ publishAt: publishDate.toISOString() }),
      });
      const result = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(result.detail || 'Не удалось изменить время публикации');
    }
    await loadPublications();
  } catch (error) {
    statusText.textContent = error.message;
    button.disabled = false;
  }
});


function refresh() {
  loadPublications().catch(error => {statusText.textContent = error.message;});
}
document.querySelector('#refreshButton').addEventListener('click', refresh);
setDefaultDate();
updatePlatformFields();
refresh();
