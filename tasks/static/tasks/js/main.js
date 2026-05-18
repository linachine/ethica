// NAVIGATION DROPDOWN

var dropdownWrap    = document.querySelector('.nav-dropdown-wrap');
var dropdownTrigger = document.querySelector('.nav-dropdown-trigger');
var dropdownMenu    = document.querySelector('.nav-dropdown-menu');
if (dropdownTrigger && dropdownMenu) {
  // Toggle account dropdown.
  dropdownTrigger.addEventListener('click', function (e) {
    e.stopPropagation();
    var open = dropdownMenu.classList.toggle('open');
    dropdownWrap.classList.toggle('active', open);
  });
  // Close dropdown when clicking anywhere else.
  document.addEventListener('click', function () {
    dropdownMenu.classList.remove('open');
    if (dropdownWrap) dropdownWrap.classList.remove('active');
  });
}


// FLASH MESSAGES

function initMessages(root) {
  (root || document).querySelectorAll('.message:not([data-autohide-bound])').forEach(function (el) {
    el.dataset.autohideBound = 'true';
    setTimeout(function () {
      el.style.transition = 'opacity .4s ease, transform .4s ease';
      el.style.opacity = '0';
      el.style.transform = 'translateX(8px)';
      setTimeout(function () { el.remove(); }, 400);
    }, 2000);
  });
}
initMessages();


// TEXTAREA CHARACTER COUNTER

document.querySelectorAll('textarea[data-counter]').forEach(function (ta) {
  var target = document.querySelector(ta.dataset.counter);
  if (!target) return;
  function update() { target.textContent = ta.value.length + ' characters'; }
  ta.addEventListener('input', update);
  update();
});


// LIVE SEARCH

function scheduleLiveSearch(input) {
  if (!input) return;
  // Debounce typing so we do not fire a request on every keystroke.
  window.clearTimeout(input._liveSearchTimer);
  input._liveSearchTimer = window.setTimeout(function () {
    var form = input.closest('form');
    var targetSelector = input.dataset.liveSearchTarget;
    var target = document.querySelector(targetSelector);
    if (!form || !targetSelector || !target) return;
    // Cancel any in-flight request for this input so only the latest result is used.
    if (input._liveSearchController) input._liveSearchController.abort();
    input._liveSearchController = new AbortController();
    var params = new URLSearchParams(new FormData(form));
    params.delete('page');
    // Build query URL from explicit data attribute, form action, or current path.
    var baseUrl = input.dataset.liveSearchUrl || form.getAttribute('action') || window.location.pathname;
    var url = baseUrl + '?' + params.toString();

    fetch(url, {
      headers: { 'X-Requested-With': 'XMLHttpRequest' },
      signal: input._liveSearchController.signal
    })
      .then(function (response) { return response.text(); })
      .then(function (html) {
        var doc = new DOMParser().parseFromString(html, 'text/html');
        var nextTarget = doc.querySelector(targetSelector);
        // Swap only the target fragment to keep the page shell untouched.
        if (nextTarget) target.replaceWith(nextTarget);
      })
      .catch(function (error) {
        if (error.name !== 'AbortError') console.error(error);
      });
  }, 300);
}
document.addEventListener('input', function (e) {
  // Trigger live search while typing.
  var input = e.target.closest('[data-live-search]');
  if (!input) return;
  scheduleLiveSearch(input);
});
document.addEventListener('change', function (e) {
  // Trigger live search for select and other change-based inputs.
  var input = e.target.closest('[data-live-search]');
  if (!input) return;
  scheduleLiveSearch(input);
});


// CONFIRMATION MODAL

var confirmOverlay = document.getElementById('confirmModal');
var confirmMsg     = document.getElementById('confirmMessage');
var confirmOkBtn   = document.getElementById('confirmOk');
var confirmCancel  = document.getElementById('confirmCancel');
var _confirmCb     = null;

function showConfirm(message, isDanger, onConfirm, label) {
  // Fallback to native confirm if modal markup is unavailable.
  if (!confirmOverlay) {
    if (window.confirm(message) && onConfirm) onConfirm();
    return;
  }
  // Configure text, button style, and callback for this interaction.
  confirmMsg.textContent = message;
  confirmOkBtn.className = 'btn btn-sm ' + (isDanger ? 'btn-danger' : 'btn-outline');
  confirmOkBtn.textContent = label || (isDanger ? 'Delete' : 'Confirm');
  _confirmCb = onConfirm;
  confirmOverlay.classList.add('open');
  confirmCancel.focus();
}

function closeConfirm() {
  // Always clear pending callback when modal closes.
  if (confirmOverlay) confirmOverlay.classList.remove('open');
  _confirmCb = null;
}

if (confirmOkBtn) {
  // Confirm action button in modal.
  confirmOkBtn.addEventListener('click', function () {
    // Snapshot callback before closing, then execute once.
    var cb = _confirmCb;
    closeConfirm();
    if (cb) cb();
  });
}
// Cancel confirmation modal.
if (confirmCancel) confirmCancel.addEventListener('click', closeConfirm);
if (confirmOverlay) {
  // Overlay click handling.
  confirmOverlay.addEventListener('click', function (e) {
    // Click outside the dialog closes the modal.
    if (e.target === confirmOverlay) closeConfirm();
  });
}
// Global Escape handler for confirmation modal.
document.addEventListener('keydown', function (e) {
  // Escape closes only when confirm modal is currently open.
  if (e.key === 'Escape' && confirmOverlay && confirmOverlay.classList.contains('open')) closeConfirm();
});
// Intercept submit for forms that require confirmation.
document.addEventListener('submit', function (e) {
  var form = e.target.closest('[data-confirm]');
  if (!form) return;
  // Intercept form submit and require explicit confirmation first.
  e.preventDefault();
  e.stopPropagation();
  e.stopImmediatePropagation();
  var isDanger = form.hasAttribute('data-confirm-danger');
  showConfirm(form.dataset.confirm, isDanger, function () { form.submit(); }, form.dataset.confirmOk || null);
}, true);


// POST PREVIEW & REVIEW MODAL

var modal                     = document.getElementById('postModal');
var modalCat                  = document.getElementById('modalCategory');
var modalTitle                = document.getElementById('modalTitle');
var modalMeta                 = document.getElementById('modalMeta');
var modalContent              = document.getElementById('modalContent');
var modalLinkBox              = document.getElementById('modalLinkBox');
var modalLink                 = document.getElementById('modalLinkAnchor');
var modalDetail               = document.getElementById('modalDetailLink');
var modalRejectionBox         = document.getElementById('modalRejectionBox');
var modalRejectionText        = document.getElementById('modalRejectionReason');
var modalPendingActions       = document.getElementById('modalPendingActions');
var modalRejectConfirmActions = document.getElementById('modalRejectConfirmActions');
var modalRejectSection        = document.getElementById('modalRejectSection');
var modalRejectInput          = document.getElementById('modalRejectInput');
var hiddenApproveForm         = document.getElementById('hiddenApproveForm');
var hiddenRejectForm          = document.getElementById('hiddenRejectForm');
var hiddenRejectReasonVal     = document.getElementById('hiddenRejectReasonVal');
var closeBtn2                 = document.getElementById('modalCloseBtn');
var modalApproveBtn           = document.getElementById('modalApproveBtn');
var modalRejectToggleBtn      = document.getElementById('modalRejectToggleBtn');
var modalRejectBackBtn        = document.getElementById('modalRejectBackBtn');
var modalConfirmRejectBtn     = document.getElementById('modalConfirmRejectBtn');

function openModal(card) {
  if (!modal) return;
  // Core post preview fields.
  modalCat.textContent     = card.dataset.category  || '';
  modalTitle.textContent   = card.dataset.title     || '';
  modalMeta.innerHTML      = 'By <strong>' + (card.dataset.author || '') + '</strong> &nbsp;&middot;&nbsp; ' + (card.dataset.date || '');
  modalContent.textContent = card.dataset.content   || '';

  // Optional external/source link.
  var link = card.dataset.link || '';
  if (link) {
    modalLink.href        = link;
    modalLink.textContent = link;
    modalLinkBox.style.display = '';
  } else {
    modalLinkBox.style.display = 'none';
  }

  // Optional rejection reason block for previously rejected items.
  var rejection = card.dataset.rejectionReason || '';
  if (modalRejectionBox) {
    if (rejection) {
      modalRejectionText.textContent = rejection;
      modalRejectionBox.style.display = '';
    } else {
      modalRejectionBox.style.display = 'none';
    }
  }

  // Optional full-page detail link.
  var href = card.dataset.href || '';
  if (href) {
    modalDetail.href = href;
    modalDetail.style.display = '';
  } else {
    modalDetail.style.display = 'none';
  }

  // Optional moderation actions, shown only for pending content.
  if (modalPendingActions && card.dataset.status === 'pending') {
    hiddenApproveForm.action = card.dataset.approveUrl || '';
    hiddenRejectForm.action  = card.dataset.rejectUrl  || '';
    modalPendingActions.style.display       = 'flex';
    modalRejectConfirmActions.style.display = 'none';
    modalRejectSection.style.display        = 'none';
    if (modalRejectInput) modalRejectInput.value = '';
  } else if (modalPendingActions) {
    modalPendingActions.style.display       = 'none';
    modalRejectConfirmActions.style.display = 'none';
    modalRejectSection.style.display        = 'none';
  }

  // Open modal, lock page scroll, and reset inner scroll position.
  modal.classList.add('open');
  document.body.style.overflow = 'hidden';
  var modalBody = modal.querySelector('.modal-body');
  if (modalBody) modalBody.scrollTop = 0;
}

function closeModal() {
  if (!modal) return;
  modal.classList.remove('open');
  document.body.style.overflow = '';
  if (modalPendingActions)       modalPendingActions.style.display       = 'none';
  if (modalRejectConfirmActions) modalRejectConfirmActions.style.display = 'none';
  if (modalRejectSection)        modalRejectSection.style.display        = 'none';
  if (modalRejectInput)          modalRejectInput.value = '';
}

var modalClickTimer = null;
function openFullPageFrom(el) {
  var href = el && el.dataset ? el.dataset.href : '';
  if (href) window.location.href = href;
}

document.addEventListener('click', function (e) {
  // Preview button interactions.
  var previewBtn = e.target.closest('.review-preview-btn');
  if (previewBtn) {
    // Double click jumps to full page; single click opens preview modal.
    if (e.detail > 1) {
      window.clearTimeout(modalClickTimer);
      openFullPageFrom(previewBtn);
      return;
    }
    window.clearTimeout(modalClickTimer);
    modalClickTimer = window.setTimeout(function () { openModal(previewBtn); }, 220);
    return;
  }

  // Post card interactions.
  var card = e.target.closest('.post-card');
  if (card) {
    // Ignore interactive elements inside the card.
    if (e.target.closest('a, button, form')) return;
    // Double click jumps to full page; single click opens preview modal.
    if (e.detail > 1) {
      window.clearTimeout(modalClickTimer);
      openFullPageFrom(card);
      return;
    }
    window.clearTimeout(modalClickTimer);
    modalClickTimer = window.setTimeout(function () { openModal(card); }, 220);
    return;
  }

  // Review row interactions.
  var row = e.target.closest('.review-row');
  if (row) {
    // Ignore interactive elements inside the row.
    if (e.target.closest('a, button, form')) return;
    // Double click jumps to full page; single click opens preview modal.
    if (e.detail > 1) {
      window.clearTimeout(modalClickTimer);
      openFullPageFrom(row);
      return;
    }
    window.clearTimeout(modalClickTimer);
    modalClickTimer = window.setTimeout(function () { openModal(row); }, 220);
  }
});

// Explicit close button handler.
if (closeBtn2) closeBtn2.addEventListener('click', closeModal);

if (modalApproveBtn) {
  // Approve action from modal.
  modalApproveBtn.addEventListener('click', function () {
    if (hiddenApproveForm) hiddenApproveForm.submit();
  });
}
if (modalRejectToggleBtn) {
  // Switch from default actions to reject confirmation UI.
  modalRejectToggleBtn.addEventListener('click', function () {
    modalPendingActions.style.display       = 'none';
    modalRejectConfirmActions.style.display = 'flex';
    modalRejectSection.style.display        = '';
    if (modalRejectInput) modalRejectInput.focus();
  });
}
if (modalRejectBackBtn) {
  // Return from reject confirmation UI to default actions.
  modalRejectBackBtn.addEventListener('click', function () {
    modalRejectConfirmActions.style.display = 'none';
    modalPendingActions.style.display       = 'flex';
    modalRejectSection.style.display        = 'none';
    if (modalRejectInput) modalRejectInput.value = '';
  });
}
if (modalConfirmRejectBtn) {
  // Submit rejection and pass optional reason text.
  modalConfirmRejectBtn.addEventListener('click', function () {
    if (hiddenRejectReasonVal) hiddenRejectReasonVal.value = modalRejectInput ? modalRejectInput.value : '';
    if (hiddenRejectForm) hiddenRejectForm.submit();
  });
}
if (modal) {
  // Click outside modal content to close.
  modal.addEventListener('click', function (e) {
    if (e.target === modal) closeModal();
  });
}
// Global Escape handler for post modal.
document.addEventListener('keydown', function (e) {
  if (e.key === 'Escape' && modal && modal.classList.contains('open')) closeModal();
});


// PAGE TRANSITIONS

var observer = new IntersectionObserver(function (entries) {
  entries.forEach(function (entry) {
    if (entry.isIntersecting) {
      entry.target.style.opacity = '1';
      entry.target.style.transform = 'translateY(0)';
      observer.unobserve(entry.target);
    }
  });
}, { threshold: 0.06 });

function revealPostCards(root) {
  root.querySelectorAll('.post-card:not([data-reveal-bound])').forEach(function (card, i) {
    card.dataset.revealBound = 'true';
    card.style.opacity = '0';
    card.style.transform = 'translateY(16px)';
    card.style.transition = 'opacity .38s ease ' + (i * 0.06) + 's, transform .38s ease ' + (i * 0.06) + 's, border-color .18s ease, box-shadow .18s ease';
    observer.observe(card);
  });
}
revealPostCards(document);

function forceWindowTop() {
  var root = document.documentElement;
  var previousScrollBehavior = root.style.scrollBehavior;
  root.style.scrollBehavior = 'auto';
  window.scrollTo(0, 0);
  requestAnimationFrame(function () {
    window.scrollTo(0, 0);
    root.style.scrollBehavior = previousScrollBehavior;
  });
}
document.body.addEventListener('htmx:afterSwap', function (e) {
  // Keep swapped pages starting at top after htmx fragment replacement.
  if (e.target && e.target.classList && e.target.classList.contains('site-main')) {
    initMessages(e.target);
    forceWindowTop();
    e.target.querySelectorAll('.post-card').forEach(function (card) {
      card.dataset.revealBound = 'true';
      card.style.opacity = '1';
      card.style.transform = 'translateY(0)';
      card.style.transition = 'border-color .18s ease, box-shadow .18s ease, transform .18s ease';
    });
  }
});
document.body.addEventListener('htmx:afterSettle', function (e) {
  // Second pass to ensure top position after browser settles layout.
  if (e.target && e.target.classList && e.target.classList.contains('site-main')) {
    forceWindowTop();
  }
});


// BACK TO TOP

var btt = document.querySelector('.back-to-top');
if (btt) {
  // Toggle visibility based on scroll distance.
  window.addEventListener('scroll', function () {
    btt.classList.toggle('visible', window.scrollY > 400);
  });
  // Smooth scroll to top on click.
  btt.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });
}
