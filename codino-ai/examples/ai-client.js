// کلاینت سبک و بدون وابستگی برای اتصال سایت Codino به سرویس Codino AI.
// این فایل را در سورس فرانت‌اند (مثلاً public/js/ai.js) قرار دهید و baseUrl را
// از تنظیمات سایت بخوانید. کلید مدل هرگز نباید در فرانت‌اند قرار بگیرد.

export function createAiClient({ baseUrl, token = "", timeoutMs = 70000 } = {}) {
  const base = String(baseUrl || "").trim().replace(/\/+$/, "");
  if (!base) throw new Error("آدرس سرویس هوش مصنوعی تنظیم نشده است.");
  const tokenValue = String(token || "").trim();

  function headers() {
    const result = { "Content-Type": "application/json" };
    if (tokenValue) result["X-Codino-Token"] = tokenValue;
    return result;
  }

  async function request(path, { method = "GET", body = null, signal = null } = {}) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    const abort = () => controller.abort();
    if (signal) {
      if (signal.aborted) controller.abort();
      else signal.addEventListener("abort", abort, { once: true });
    }
    let response;
    try {
      response = await fetch(`${base}${path}`, {
        method,
        headers: headers(),
        body: body === null ? undefined : JSON.stringify(body),
        signal: controller.signal,
      });
    } catch (error) {
      if (controller.signal.aborted) {
        const timeout = new Error("پاسخ دستیار طول کشید؛ لطفاً دوباره تلاش کنید.");
        timeout.code = "client_timeout";
        throw timeout;
      }
      const network = new Error("ارتباط با دستیار برقرار نشد؛ اتصال خود را بررسی کنید.");
      network.code = "network_error";
      network.cause = error;
      throw network;
    } finally {
      clearTimeout(timer);
      if (signal) signal.removeEventListener("abort", abort);
    }

    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const failure = new Error(data.error || "دستیار در حال حاضر در دسترس نیست.");
      failure.code = data.code || `http_${response.status}`;
      failure.status = response.status;
      failure.retryAfter = Number(response.headers.get("Retry-After")) || null;
      throw failure;
    }
    return data;
  }

  return {
    /** وضعیت سرویس و فعال بودن دستیار را برمی‌گرداند. */
    health() {
      return request("/health");
    },

    /**
     * پیام‌ها را به دستیار می‌فرستد و متن پاسخ را برمی‌گرداند.
     * messages: [{ role: "user" | "assistant", content: "..." }]
     * mode: "chat" | "hint" | "review" | "debug"
     * context: اطلاعات اختیاری صفحه مثل problem_title، language، code، verdict
     */
    async chat(messages, { mode = "chat", context = null, signal = null } = {}) {
      const body = { messages, mode };
      if (context) body.context = context;
      const data = await request("/v1/chat", { method: "POST", body, signal });
      return data.reply;
    },
  };
}
