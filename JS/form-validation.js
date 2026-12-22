(function () {
  "use strict";

  const disposableDomains = [
    "mailinator.com",
    "10minutemail.com",
    "tempmail.com",
    "guerrillamail.com",
    "yopmail.com",
    "sharklasers.com",
    "throwawaymail.com",
    "burnermail.io"
  ];

  const spamWords = ["casino", "crypto", "loan offer", "viagra", "betting", "telegram promo"];

  function track(name, payload) {
    if (typeof window.gpsplTrack === "function") {
      window.gpsplTrack(name, payload || {});
    }
  }

  function visibleFields(form) {
    return Array.from(form.querySelectorAll("input, select, textarea")).filter((field) => {
      return field.type !== "hidden" && field.type !== "submit" && field.type !== "button" && !field.disabled && field.offsetParent !== null;
    });
  }

  function statusBox(form) {
    let box = form.querySelector(".form-submit-status");
    if (!box) {
      box = document.createElement("div");
      box.className = "form-submit-status";
      box.setAttribute("role", "status");
      form.appendChild(box);
    }
    return box;
  }

  function setFieldError(field, message) {
    field.classList.add("has-error");
    field.setAttribute("aria-invalid", "true");
    let error = field.parentElement && field.parentElement.querySelector(".form-field-error[data-for=\"" + field.name + "\"]");
    if (!error && field.parentElement) {
      error = document.createElement("small");
      error.className = "form-field-error";
      error.dataset.for = field.name || "";
      field.parentElement.appendChild(error);
    }
    if (error) error.textContent = message;
  }

  function clearErrors(form) {
    form.querySelectorAll(".has-error").forEach((field) => {
      field.classList.remove("has-error");
      field.removeAttribute("aria-invalid");
    });
    form.querySelectorAll(".form-field-error").forEach((node) => node.remove());
    const box = form.querySelector(".form-submit-status");
    if (box) {
      box.textContent = "";
      box.className = "form-submit-status";
    }
  }

  window.__gpspl_page_load_time = Date.now();

  const dummyPhones = [
    "1234567890", "0123456789", "9876543210", "8765432109",
    "9898989898", "9090909090", "1212121212", "9000000000",
    "9999900000", "9876500000", "1122334455", "9988776655"
  ];

  function getDomain(email) {
    return String(email || "").split("@").pop().toLowerCase().trim();
  }

  function validate(form) {
    const errors = [];
    const fields = visibleFields(form);
    const email = form.querySelector("input[type='email'], input[name*='email' i]");
    const phone = form.querySelector("input[type='tel'], input[name*='phone' i], input[name*='mobile' i]");
    const message = form.querySelector("textarea, input[name*='message' i], input[name*='detail' i]");
    const honeypot = form.querySelector("input[name='bot-field']");
    const honeypot2 = form.querySelector("input[name='website_url_hp']");

    if ((honeypot && honeypot.value.trim()) || (honeypot2 && honeypot2.value.trim())) {
      errors.push({ field: honeypot || honeypot2, message: "Spam submission blocked." });
    }

    fields.forEach((field) => {
      if (field.required && !String(field.value || "").trim()) {
        errors.push({ field, message: "This field is required." });
      }
    });

    if (email && email.value.trim()) {
      const value = email.value.trim();
      const domain = getDomain(value);
      const validEmail = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/i.test(value);
      if (!validEmail) {
        errors.push({ field: email, message: "Please enter a valid email address." });
      } else if (disposableDomains.includes(domain)) {
        errors.push({ field: email, message: "Please use a genuine business email address." });
      }
    }

    if (phone && phone.value.trim()) {
      const normalized = phone.value.replace(/\D/g, "").slice(-10);
      const validPhone = /^[6-9]\d{9}$/.test(normalized) && !/^(.)\1{9}$/.test(normalized) && !dummyPhones.includes(normalized);
      if (!validPhone) {
        errors.push({ field: phone, message: "Please enter a valid 10-digit mobile number starting with 6, 7, 8, or 9." });
      }
    }

    if (message && message.value.trim()) {
      const value = message.value.trim().toLowerCase();
      const urlCount = (value.match(/https?:\/\//g) || []).length;
      if (urlCount > 2 || spamWords.some((word) => value.includes(word))) {
        errors.push({ field: message, message: "Please share only genuine project or enquiry details." });
      }
    }

    return errors;
  }

  function enrichHiddenFields(form) {
    const pageUrl = form.querySelector("input[name='page_url']");
    const submittedAt = form.querySelector("input[name='submitted_at']");
    if (pageUrl) pageUrl.value = window.location.href;
    if (submittedAt) submittedAt.value = new Date().toISOString();

    let timeToken = form.querySelector("input[name='form_time_token']");
    if (!timeToken) {
      timeToken = document.createElement("input");
      timeToken.type = "hidden";
      timeToken.name = "form_time_token";
      form.appendChild(timeToken);
    }
    try {
      const loadTime = window.__gpspl_page_load_time || (Date.now() - 3500);
      timeToken.value = btoa(JSON.stringify({ t: loadTime, r: Math.random().toString(36).slice(2, 8) }));
    } catch (e) {}
  }

  async function submitToNetlifyForms(form, formData) {
    if (!form.hasAttribute("data-netlify")) return false;
    const formName = form.getAttribute("name");
    if (!formName) return false;
    const payload = new URLSearchParams();
    payload.set("form-name", formName);
    const grouped = new Map();
    for (const [k, v] of formData.entries()) {
      if (k === "form-name" || k === "form_time_token" || k === "cf-turnstile-response") continue;
      if (k === "bot-field" && !String(v || "").trim()) continue;
      const val = String(v ?? "").trim();
      if (!val) continue;
      if (!grouped.has(k)) grouped.set(k, []);
      grouped.get(k).push(val);
    }
    for (const [k, vals] of grouped.entries()) {
      payload.set(k, vals.join(", "));
    }
    const attr = typeof window.gpsplLeadAttribution === "function" ? (window.gpsplLeadAttribution() || {}) : {};
    if (attr.landing_page && !payload.has("landing_page")) payload.set("landing_page", String(attr.landing_page).slice(0, 180));
    if (attr.source && !payload.has("utm_source")) payload.set("utm_source", String(attr.source).slice(0, 120));
    if (attr.medium && !payload.has("utm_medium")) payload.set("utm_medium", String(attr.medium).slice(0, 120));
    const netlifyResp = await fetch("/", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: payload.toString(),
      signal: AbortSignal.timeout(10000)
    });
    return netlifyResp.ok;
  }

  function initFormValidation() {
    document.querySelectorAll("form").forEach((form) => {
      // Skip custom-handled forms (Room configurator proposal, Distribution desk, BOQ engine, Fast quote)
      if (form.id === "consultantProposalForm" || form.id === "distributionSupplyForm" || form.id === "enterpriseBoqForm" || form.id === "fastQuoteForm" || form.id === "heroExpressForm" || form.classList.contains("hero-express-form") || form.dataset.customHandler === "true") {
        return;
      }

      if (form.dataset.validationBound === "true") return;
      form.dataset.validationBound = "true";
      form.setAttribute("novalidate", "novalidate");
      let submissionPending = false;

      form.addEventListener("submit", (event) => {
        if (submissionPending) {
          event.preventDefault();
          return;
        }
        clearErrors(form);
        enrichHiddenFields(form);
        const errors = validate(form);
        const label = form.dataset.leadForm || form.getAttribute("name") || "website_form";

        if (errors.length) {
          event.preventDefault();
          errors.forEach((error) => {
            if (error.field && error.field.type !== "hidden") setFieldError(error.field, error.message);
          });
          const box = statusBox(form);
          box.className = "form-submit-status is-error";
          box.textContent = "Please correct the highlighted fields before submitting.";
          track("lead_form_validation_failed", { form_name: label, error_count: errors.length, page_url: window.location.href });
          const firstVisibleError = errors.find((error) => error.field && error.field.type !== "hidden");
          if (firstVisibleError) firstVisibleError.field.focus({ preventScroll: false });
          return;
        }

        // Form is valid - process submission
        event.preventDefault();

        submissionPending = true;
        const submitBtn = form.querySelector('button[type="submit"], input[type="submit"]');
        if (submitBtn) {
          submitBtn.disabled = true;
          if (submitBtn.tagName === "INPUT") submitBtn.value = "Sending...";
          else submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Submitting Enquiry...';
        }

        const box = statusBox(form);
        box.className = "form-submit-status is-active";
        box.textContent = "Submitting your enquiry securely...";
        track("lead_form_validated", { form_name: label, page_url: window.location.href });

        const formData = new FormData(form);
        const projectContext = [
          ["Buyer role", formData.get("buyer_role")],
          ["Purchase scope", formData.get("purchase_scope")],
          ["Quantity / rooms / sites", formData.get("quantity_scope")],
          ["Company / institution", formData.get("company")],
          ["Project city", formData.get("city")],
          ["Expected timing", formData.get("timeline")]
        ].filter(([, value]) => value).map(([label, value]) => label + ": " + String(value).slice(0, 100)).join("\n");
        const leadData = {
          category: form.getAttribute("name") && form.getAttribute("name").includes("career") ? "CAREER APPLICATION" : "CONTACT INQUIRY",
          name: formData.get("name") || formData.get("full_name") || "Website Inquirer",
          email: formData.get("email") || "",
          phone: formData.get("phone") || "",
          company: formData.get("company") || formData.get("current_city") || "Not Specified",
          source: label,
          details: Array.from(formData.entries()).filter(([k]) => !k.startsWith("bot-") && k !== "page_url" && k !== "submitted_at").map(([k, v]) => k + ": " + v).join(" | "),
          page: window.location.pathname
        };

        // Confirm one authoritative delivery before success or navigation.
        const controller = new AbortController();
        const timeout = setTimeout(() => controller.abort(), 20000);
        fetch("/.netlify/functions/submit-enquiry", {
          method: "POST",
          keepalive: true,
          signal: controller.signal,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            attribution: window.gpsplLeadAttribution?.() || {},
            name: leadData.name, email: leadData.email, phone: leadData.phone,
            company: leadData.company, location: formData.get("location") || formData.get("city") || "",
            requirement: formData.get("requirement") || leadData.category,
            message: [projectContext, formData.get("message") || leadData.details].filter(Boolean).join("\n\n"), lead_source: label,
            timeline: formData.get("timeline") || "", budget: formData.get("budget") || "",
            "bot-field": formData.get("bot-field") || "",
            form_time_token: formData.get("form_time_token") || "",
            "cf-turnstile-response": formData.get("cf-turnstile-response") || ""
          })
        }).then(async response => {
          const data = await response.json().catch(() => ({}));
          if (!response.ok || data.success !== true || data.skipped || data.status === "queued") {
            const err = new Error(data.error || "Your enquiry was not confirmed. Please retry or contact GPSPL directly.");
            err.statusCode = response.status;
            throw err;
          }
          clearTimeout(timeout);
          box.className = "form-submit-status is-success";
          box.textContent = "Your enquiry has been accepted by the GPSPL project desk.";
          document.dispatchEvent(new CustomEvent("gpspl:lead-form-success", { detail: { form_name: label, form_source: label, lead_id: data.leadId || "", is_duplicate: data.isDuplicate === true } }));
          const action = new URL(form.getAttribute("action") || "/thank-you", window.location.href);
          if (action.origin === window.location.origin && /\/thank-you(?:\.html)?\/?$/.test(action.pathname)) {
            window.location.assign(action.href);
          }
        }).catch(async error => {
          submissionPending = false;
          clearTimeout(timeout);

          // Durable backup: capture valid enquiries in Netlify Forms when Resend email delivery is unavailable
          let netlifySaved = false;
          if (!error.statusCode || error.statusCode >= 500) {
            try {
              netlifySaved = await submitToNetlifyForms(form, formData);
            } catch (_) {
              netlifySaved = false;
            }
          }

          const recovery = document.createElement("div");
          recovery.style.marginTop = "12px";
          const recoveryTitle = document.createElement("p");
          recoveryTitle.style.margin = "0 0 10px 0";
          recoveryTitle.style.fontWeight = "600";
          recoveryTitle.textContent = netlifySaved
            ? "For fastest callback from our engineering desk, you can also send this directly:"
            : "Send your filled requirement directly to the GPSPL project desk in one tap:";
          recovery.appendChild(recoveryTitle);

          const actionsRow = document.createElement("div");
          actionsRow.style.display = "flex";
          actionsRow.style.flexWrap = "wrap";
          actionsRow.style.gap = "10px";

          const requirement = String(formData.get("requirement") || "AV equipment or integration").slice(0, 120);
          const contactContext = [
            ["Name", leadData.name], ["Phone", leadData.phone], ["Email", leadData.email]
          ].filter(([, value]) => value).map(([key, value]) => key + ": " + String(value).slice(0, 120)).join("\n");
          const message = [contactContext, projectContext, String(formData.get("message") || "").slice(0, 1500),
            "Enquiry page: " + window.location.origin + window.location.pathname
          ].filter(Boolean).join("\n\n");

          const btnStyle = (bg) => `display:inline-flex;align-items:center;gap:6px;padding:10px 16px;border-radius:8px;font-weight:700;font-size:0.9rem;text-decoration:none;color:#ffffff;background:${bg};`;

          const whatsapp = document.createElement("a");
          whatsapp.href = "https://wa.me/918920830377?text=" + encodeURIComponent(
            (netlifySaved
              ? "Hello GPSPL, I just submitted an enquiry on gpspl.co.in. Requirement: "
              : "Hello GPSPL, my website enquiry was not confirmed. Requirement: ") +
            requirement + (message ? "\n\n" + message : "")
          );
          whatsapp.textContent = "Send on WhatsApp Now";
          whatsapp.target = "_blank";
          whatsapp.rel = "noopener noreferrer";
          whatsapp.style.cssText = btnStyle("#15803d");
          actionsRow.appendChild(whatsapp);

          const call = document.createElement("a");
          call.href = "tel:+918920830377";
          call.textContent = "Call +91 89208 30377";
          call.style.cssText = btnStyle("#0f172a");
          actionsRow.appendChild(call);

          const email = document.createElement("a");
          email.href = "mailto:global@gpspl.co.in?subject=" + encodeURIComponent("AV enquiry: " + requirement) +
            "&body=" + encodeURIComponent("Hello GPSPL,\n\n" + message);
          email.textContent = "Email global@gpspl.co.in";
          email.style.cssText = btnStyle("#d82d2d");
          actionsRow.appendChild(email);

          recovery.appendChild(actionsRow);
          const sendNote = document.createElement("p");
          sendNote.style.margin = "8px 0 0 0";
          sendNote.style.fontSize = "0.86rem";
          sendNote.textContent = netlifySaved
            ? "Note: Your form details are saved in the GPSPL enquiry queue. WhatsApp and email open a draft; press Send there only if you want an instant ping."
            : "WhatsApp and email open a draft; please press Send there to share your enquiry. Opening a draft does not confirm delivery.";
          recovery.appendChild(sendNote);

          if (netlifySaved) {
            box.className = "form-submit-status is-success";
            box.textContent = "Enquiry saved for the GPSPL project desk (email alert pending server configuration).";
            box.appendChild(recovery);
            if (submitBtn) {
              submitBtn.disabled = false;
              if (submitBtn.tagName === "INPUT") submitBtn.value = "Submit Another Enquiry";
              else submitBtn.textContent = "Submit Another Enquiry";
            }
            document.dispatchEvent(new CustomEvent("gpspl:lead-form-backup-saved", {
              detail: { form_name: label, delivery_channel: "netlify_forms_backup" }
            }));
          } else {
            box.className = "form-submit-status is-error";
            box.textContent = error.name === "AbortError"
              ? "Delivery is taking longer than expected. Send directly on WhatsApp or call +91 89208 30377."
              : error.message;
            box.appendChild(recovery);
            if (submitBtn) {
              submitBtn.disabled = false;
              if (submitBtn.tagName === "INPUT") submitBtn.value = "Submit Again";
              else submitBtn.textContent = submitBtn.dataset.submitLabel || "Retry Enquiry";
            }
            document.dispatchEvent(new CustomEvent("gpspl:lead-form-error", { detail: { form_name: label, error_message: error.message } }));
          }
        });
      });
    });
  }

  window.gpsplInitFormValidation = initFormValidation;

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initFormValidation);
  } else {
    initFormValidation();
  }

  document.addEventListener("gpspl:module-loaded", initFormValidation);
})();
