/**
 * faq-data.js
 * ─────────────────────────────────────────────────────────────────────────────
 * FAQ knowledge base. Add, remove, or edit entries freely.
 *
 * Each entry:
 *   id     – unique number
 *   topic  – category pill filter (must match a button in index.html)
 *   q      – the canonical question shown in UI suggestions
 *   a      – the answer the chatbot returns
 *   tags   – extra keywords / synonyms that improve NLP matching
 * ─────────────────────────────────────────────────────────────────────────────
 */

const FAQ_DB = [
  // ── Account ───────────────────────────────────────────────
  {
    id: 1, topic: 'account',
    q: 'How do I create an account?',
    a: 'Creating an account is quick and easy! Click the "Sign Up" button on our homepage, enter your email address, choose a password, and verify your email. You\'ll be up and running in under 2 minutes.',
    tags: ['register', 'signup', 'new account', 'join', 'sign up']
  },
  {
    id: 2, topic: 'account',
    q: 'I forgot my password. How do I reset it?',
    a: 'No worries! Click "Forgot Password" on the login page and enter your email. We\'ll send you a secure reset link valid for 24 hours. Check your spam folder if you don\'t see it within a few minutes.',
    tags: ['reset password', 'lost password', 'cant login', 'forgot', 'change password']
  },
  {
    id: 3, topic: 'account',
    q: 'How do I update my email address?',
    a: 'Go to Settings → Account → Contact Info, then click "Edit" next to your email. You\'ll need to verify the new address before the change takes effect. The old email will receive a notification as a security measure.',
    tags: ['change email', 'update email', 'new email', 'edit email']
  },
  {
    id: 4, topic: 'account',
    q: 'Can I have multiple accounts?',
    a: 'Each person is allowed one account per email address. However, you can manage multiple businesses or profiles under a single account using our workspace feature under Settings → Workspaces.',
    tags: ['multiple accounts', 'two accounts', 'duplicate account', 'second account']
  },
  {
    id: 5, topic: 'account',
    q: 'How do I delete my account?',
    a: 'You can delete your account from Settings → Account → Danger Zone → Delete Account. This is permanent and irreversible — all your data will be erased within 30 days per our data retention policy. We recommend exporting your data first from Settings → Export.',
    tags: ['delete account', 'close account', 'remove account', 'deactivate', 'terminate']
  },

  // ── Billing ───────────────────────────────────────────────
  {
    id: 6, topic: 'billing',
    q: 'What payment methods do you accept?',
    a: 'We accept Visa, Mastercard, American Express, PayPal, Apple Pay, Google Pay, and bank transfers (ACH/SEPA). All transactions are encrypted using 256-bit SSL. We don\'t store your card details — they\'re handled securely by Stripe.',
    tags: ['payment', 'credit card', 'pay', 'debit card', 'paypal', 'apple pay']
  },
  {
    id: 7, topic: 'billing',
    q: 'How do I cancel my subscription?',
    a: 'You can cancel anytime from Settings → Billing → Subscription → Cancel Plan. Your access continues until the end of your current billing period — we don\'t charge cancellation fees. You can reactivate later and your data will still be there.',
    tags: ['cancel', 'unsubscribe', 'stop subscription', 'end plan', 'cancel plan']
  },
  {
    id: 8, topic: 'billing',
    q: 'When will I be charged?',
    a: 'Subscriptions renew automatically on your billing anniversary date. You\'ll receive an email reminder 7 days before each renewal. You can view your next billing date and amount in Settings → Billing → Billing History.',
    tags: ['charge', 'invoice', 'next payment', 'renewal date', 'billing date']
  },
  {
    id: 9, topic: 'billing',
    q: 'Can I get a refund?',
    a: 'We offer a full refund within 30 days of purchase, no questions asked. For subscriptions, we prorate refunds for unused time if you cancel after 30 days. Contact billing@support.com with your order number and we\'ll process it within 3–5 business days.',
    tags: ['refund', 'money back', 'get money back', 'reimbursement', 'return money']
  },
  {
    id: 10, topic: 'billing',
    q: 'Do you offer discounts for annual billing?',
    a: 'Yes — switching to annual billing saves you 20% compared to monthly. Nonprofits and educational institutions qualify for an additional 15% discount. Contact our sales team for volume pricing if you need more than 25 seats.',
    tags: ['discount', 'annual', 'yearly', 'save money', 'cheaper', 'nonprofit', 'edu']
  },

  // ── Shipping ──────────────────────────────────────────────
  {
    id: 11, topic: 'shipping',
    q: 'How long does shipping take?',
    a: 'Standard shipping takes 5–7 business days. Expedited (2-day) and overnight options are available at checkout. International orders take 10–21 days depending on customs. All orders ship with tracking — you\'ll get an email as soon as your package leaves our warehouse.',
    tags: ['delivery', 'how long', 'shipping time', 'when will arrive', 'estimated delivery']
  },
  {
    id: 12, topic: 'shipping',
    q: 'Do you ship internationally?',
    a: 'Yes! We ship to over 80 countries. International shipping costs and delivery times are calculated at checkout based on your location. Please note that customs duties and import taxes are the responsibility of the recipient and vary by country.',
    tags: ['international', 'worldwide', 'overseas', 'global shipping', 'outside us']
  },
  {
    id: 13, topic: 'shipping',
    q: 'How do I track my order?',
    a: 'Once your order ships, you\'ll receive a tracking email with a link to the carrier\'s tracking page. You can also log in to your account and visit Orders → Track Shipment. Updates are provided in real-time from the carrier.',
    tags: ['track order', 'tracking number', 'where is my order', 'shipment status', 'track package']
  },

  // ── Product ───────────────────────────────────────────────
  {
    id: 14, topic: 'product',
    q: 'Is there a free trial?',
    a: 'Absolutely! Every new account gets a 14-day free trial of our Pro plan — no credit card required. You\'ll get access to all features so you can properly evaluate whether we\'re a good fit. We\'ll remind you before the trial ends.',
    tags: ['trial', 'free trial', 'try for free', 'demo', 'test', 'evaluation']
  },
  {
    id: 15, topic: 'product',
    q: 'What is the difference between the plans?',
    a: 'Our Starter plan covers 1 user and basic features. Pro adds advanced analytics, integrations, and up to 10 users. Enterprise is fully custom with dedicated support, SSO, and SLA guarantees. Visit our Pricing page for a full feature comparison table.',
    tags: ['plans', 'pricing', 'pro vs starter', 'enterprise', 'difference between', 'features']
  },
  {
    id: 16, topic: 'product',
    q: 'Can I use the product offline?',
    a: 'Our mobile apps (iOS and Android) support offline mode for core features. Any changes sync automatically when you\'re back online. The web app requires an internet connection for full functionality.',
    tags: ['offline', 'no internet', 'without connection', 'mobile', 'ios', 'android']
  },

  // ── Returns ───────────────────────────────────────────────
  {
    id: 17, topic: 'returns',
    q: 'What is your return policy?',
    a: 'We accept returns within 30 days of delivery for items in their original condition and packaging. Digital products and downloadable content are non-refundable. Start a return from your account under Orders → Return Item, and we\'ll email you a prepaid shipping label.',
    tags: ['return', 'return policy', 'send back', 'exchange', '30 day return']
  },
  {
    id: 18, topic: 'returns',
    q: 'How long does a return take to process?',
    a: 'Once we receive your returned item, processing takes 3–5 business days. Refunds are issued to your original payment method and typically appear within 5–10 business days depending on your bank. You\'ll get a confirmation email at each step.',
    tags: ['return time', 'how long refund', 'refund processing', 'return status', 'processing time']
  },

  // ── Support ───────────────────────────────────────────────
  {
    id: 19, topic: 'support',
    q: 'How do I contact customer support?',
    a: 'You can reach us via live chat (bottom right of any page, available 9am–9pm EST), email at support@company.com (response within 4 hours), or call 1-800-555-0100 (Mon–Fri, 9am–6pm EST). Pro and Enterprise customers get priority queuing.',
    tags: ['contact', 'customer service', 'help', 'email support', 'phone', 'live chat']
  },
  {
    id: 20, topic: 'support',
    q: 'Is there a knowledge base or documentation?',
    a: 'Yes! We have an extensive Help Center at help.company.com with step-by-step guides, video tutorials, and API documentation. Our community forum is also a great resource where you can ask questions and get answers from other users and our team.',
    tags: ['documentation', 'docs', 'help center', 'guide', 'tutorial', 'knowledge base', 'api docs']
  },
];
