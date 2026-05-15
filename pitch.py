"""
Rule-based pitch generator — no external API required.
Detects business type from scraped keywords, then fills predefined templates.
"""

# ── BUSINESS TYPE DEFINITIONS ────────────────────────────────────────────
# Each entry: keywords, industry label, pain_points, ai_opportunities, pitch template
# Template placeholders: {name}

BUSINESS_TYPES = [
    {
        'keywords': ['restaurant', 'cafe', 'food', 'menu', 'dining', 'eat', 'pizza', 'burger',
                     'sushi', 'breakfast', 'lunch', 'dinner', 'cuisine', 'kitchen', 'chef'],
        'industry': 'Restaurant & Food Service',
        'pain_points': [
            'Staff spending hours answering repetitive phone calls and reservation questions',
            'Missed leads from customers who leave without booking a table',
            'Manual follow-up with past customers for promotions takes too long',
            'No system to handle online orders and queries after hours',
        ],
        'ai_opportunities': [
            'AI chatbot handles reservations and FAQs 24/7 — no staff needed',
            'Automated review requests sent after every visit to boost ratings',
            'Loyalty follow-up campaigns sent automatically to past customers',
            'AI answers menu questions and upsells specials via chat or SMS',
        ],
        'pitch': (
            "Hey {name}, I noticed you're probably spending a lot of time answering "
            "the same reservation and menu questions over and over. "
            "I help restaurants automate that — an AI agent handles bookings, "
            "answers FAQs, and follows up with past customers automatically. "
            "Most of my clients save 10+ hours a week. "
            "Could I show you how in a quick 15-minute call?"
        ),
    },
    {
        'keywords': ['real estate', 'property', 'homes', 'listings', 'mortgage', 'realtor',
                     'rent', 'lease', 'apartment', 'house', 'condo', 'realty', 'agent',
                     'remax', 'zillow', 'century21', 'keller', 'coldwell', 'sotheby',
                     'rightmove', 'zoopla', 'trulia', 'bayut', 'lamudi', 'proptech'],
        'industry': 'Real Estate',
        'pain_points': [
            'Following up with hundreds of leads manually is time-consuming and inconsistent',
            'Leads go cold because agents are too busy to respond within the first hour',
            'Scheduling property viewings requires constant back-and-forth communication',
            'No system to nurture long-term buyers who are not ready to commit yet',
        ],
        'ai_opportunities': [
            'AI instantly responds to every lead within seconds — day or night',
            'Automated follow-up sequences keep cold leads warm for months',
            'AI books property viewings directly into agents\' calendars',
            'Chatbot qualifies leads and segments buyers vs renters automatically',
        ],
        'pitch': (
            "Hey {name}, in real estate the first agent to respond wins the client — "
            "but manually chasing every lead is exhausting. "
            "I build AI systems that instantly respond to every inquiry, "
            "qualify buyers, and book viewings automatically. "
            "No more leads falling through the cracks. "
            "Can I show you a quick demo this week?"
        ),
    },
    {
        'keywords': ['dental', 'dentist', 'teeth', 'clinic', 'doctor', 'medical', 'health',
                     'hospital', 'patient', 'appointment', 'therapy', 'physio', 'care', 'wellness'],
        'industry': 'Healthcare & Medical',
        'pain_points': [
            'Front desk overwhelmed with appointment calls, reminders, and rescheduling',
            'High no-show rate due to manual or absent reminder systems',
            'New patient inquiries go unanswered outside office hours',
            'Staff time wasted on repetitive intake forms and FAQ calls',
        ],
        'ai_opportunities': [
            'AI receptionist books and confirms appointments around the clock',
            'Automated SMS reminders cut no-shows by up to 40%',
            'AI handles new patient FAQs and pre-fills intake information',
            'Follow-up messages after visits to collect reviews and re-book',
        ],
        'pitch': (
            "Hey {name}, I work with healthcare practices to eliminate the chaos "
            "at the front desk. An AI agent can handle appointment bookings, "
            "send reminders, and answer patient questions 24/7 — "
            "so your team focuses on care, not admin. "
            "Most practices cut no-shows significantly within the first month. "
            "Worth a 15-minute chat?"
        ),
    },
    {
        'keywords': ['law', 'legal', 'attorney', 'lawyer', 'firm', 'solicitor', 'counsel',
                     'litigation', 'contract', 'compliance', 'court', 'justice'],
        'industry': 'Legal Services',
        'pain_points': [
            'Attorneys lose billable hours to repetitive admin and client intake calls',
            'Potential clients leave the website without booking a consultation',
            'Following up on document requests and deadlines is manual and error-prone',
            'After-hours inquiries go unanswered, losing clients to faster firms',
        ],
        'ai_opportunities': [
            'AI chatbot qualifies prospects and books consultations automatically',
            'Automated intake forms and document collection before the first meeting',
            'Deadline reminders and client follow-ups handled without staff involvement',
            'AI answers common legal FAQs to reduce low-value phone calls',
        ],
        'pitch': (
            "Hey {name}, legal clients choose the firm that responds fastest. "
            "I help law firms automate client intake, follow-up, and scheduling "
            "so no potential case slips through the cracks — even after hours. "
            "Your team spends less time on admin and more time on billable work. "
            "Can I walk you through it in 15 minutes?"
        ),
    },
    {
        'keywords': ['gym', 'fitness', 'yoga', 'pilates', 'workout', 'training', 'coach',
                     'sport', 'crossfit', 'bootcamp', 'personal trainer', 'wellness', 'studio'],
        'industry': 'Fitness & Wellness',
        'pain_points': [
            'Leads who enquire about memberships often go cold before staff follow up',
            'Manual class booking and cancellation takes up front-desk time',
            'Member retention is low because there is no automated re-engagement',
            'Promotions and offers are sent manually with inconsistent timing',
        ],
        'ai_opportunities': [
            'AI follows up with every enquiry within minutes to convert leads',
            'Automated class booking, reminders, and waitlist management',
            'Re-engagement campaigns for inactive members sent automatically',
            'Chatbot sells memberships and class packages directly via chat',
        ],
        'pitch': (
            "Hey {name}, most gyms lose 30% of their leads simply from slow follow-up. "
            "I help fitness businesses automate lead response, class bookings, "
            "and member re-engagement — so you grow without adding staff. "
            "I'd love to show you how this works for a studio like yours. "
            "Free for a quick call this week?"
        ),
    },
    {
        'keywords': ['ecommerce', 'shop', 'store', 'buy', 'cart', 'product', 'shipping',
                     'retail', 'order', 'delivery', 'fashion', 'clothing', 'accessories'],
        'industry': 'E-Commerce & Retail',
        'pain_points': [
            'Customer support team overwhelmed with repetitive order and shipping questions',
            'Abandoned carts never followed up on, leaving revenue on the table',
            'Returns and refund requests handled manually, slowing resolution time',
            'No automated system to upsell or re-engage past buyers',
        ],
        'ai_opportunities': [
            'AI customer service agent handles 80% of support tickets automatically',
            'Abandoned cart recovery messages sent within minutes via SMS or email',
            'Automated post-purchase sequences to drive repeat orders',
            'AI recommends products and upsells based on browsing history',
        ],
        'pitch': (
            "Hey {name}, e-commerce businesses leave a lot of money in abandoned carts "
            "and unanswered support tickets. "
            "I help online stores automate customer service, cart recovery, "
            "and repeat-purchase campaigns using AI agents. "
            "One client recovered 22% more revenue in the first month. "
            "Can I show you how in 15 minutes?"
        ),
    },
    {
        'keywords': ['marketing', 'agency', 'brand', 'seo', 'advertising', 'social media',
                     'content', 'digital', 'pr', 'campaign', 'creative', 'media'],
        'industry': 'Marketing & Advertising',
        'pain_points': [
            'Client reporting and updates take hours of manual work each week',
            'Lead generation and outreach handled manually with low conversion',
            'Onboarding new clients involves repetitive back-and-forth emails',
            'No system to automatically follow up with prospects after proposals',
        ],
        'ai_opportunities': [
            'Automated client reporting dashboards with AI-written summaries',
            'AI outreach sequences that personalise messages at scale',
            'Onboarding bots collect client assets and info without email chains',
            'Proposal follow-up automation to close more deals faster',
        ],
        'pitch': (
            "Hey {name}, marketing agencies waste hours every week on reporting, "
            "onboarding, and chasing follow-ups. "
            "I build AI systems that automate all of that — "
            "so your team focuses on strategy and creative work, not admin. "
            "I'd love to show you what this looks like for an agency your size. "
            "Have 15 minutes this week?"
        ),
    },
    {
        'keywords': ['accountant', 'accounting', 'bookkeeping', 'finance', 'tax', 'payroll',
                     'audit', 'cpa', 'financial', 'bank', 'insurance', 'invest', 'wealth'],
        'industry': 'Finance & Accounting',
        'pain_points': [
            'Chasing clients for documents and signatures takes significant staff time',
            'Tax season creates a bottleneck that delays client service',
            'New client intake is slow due to manual data collection and forms',
            'Appointment scheduling and reminders handled manually and inconsistently',
        ],
        'ai_opportunities': [
            'AI automatically chases clients for missing documents via SMS or email',
            'Automated appointment booking and deadline reminder systems',
            'AI-powered intake forms that collect data before the first meeting',
            'Client portal chatbot answers common questions without staff involvement',
        ],
        'pitch': (
            "Hey {name}, finance professionals lose hours every week chasing "
            "documents and answering the same client questions. "
            "I automate that — AI follows up on missing info, books appointments, "
            "and handles common queries so your team focuses on high-value work. "
            "Worth a 15-minute conversation to see if it fits?"
        ),
    },
    {
        'keywords': ['tech', 'software', 'saas', 'api', 'cloud', 'developer', 'startup',
                     'platform', 'app', 'mobile', 'web', 'data', 'analytics', 'automation',
                     'integration', 'devops', 'coding', 'engineering', 'digital', 'ai',
                     'machine learning', 'artificial intelligence', 'cybersecurity', 'iot'],
        'industry': 'Technology & SaaS',
        'pain_points': [
            'Sales team spends hours on manual outreach and lead qualification',
            'Customer onboarding and support tickets handled manually, slowing growth',
            'No automated system to follow up with trial users who did not convert',
            'Churn goes undetected because there is no proactive re-engagement workflow',
        ],
        'ai_opportunities': [
            'AI qualifies and routes inbound leads automatically before sales gets involved',
            'Automated onboarding sequences guide trial users to activation milestones',
            'AI support agent handles Tier-1 tickets and FAQs without human intervention',
            'Churn prediction triggers automated re-engagement campaigns for at-risk users',
        ],
        'pitch': (
            "Hey {name}, SaaS companies lose a huge chunk of trial users simply because "
            "there is no automated follow-up pushing them to activation. "
            "I build AI systems that qualify leads, guide onboarding, and handle "
            "support tickets automatically — so your team focuses on growth, not admin. "
            "Can I show you a quick demo this week?"
        ),
    },
    {
        'keywords': ['hotel', 'travel', 'tourism', 'booking', 'resort', 'hospitality',
                     'accommodation', 'stay', 'guest', 'room', 'vacation', 'tour', 'airbnb'],
        'industry': 'Hospitality & Travel',
        'pain_points': [
            'Guest inquiries about availability, pricing, and amenities pile up unanswered',
            'Manual booking confirmations and pre-arrival info take front-desk time',
            'No automated system to collect reviews or re-engage past guests',
            'Upselling room upgrades or experiences is inconsistent and manual',
        ],
        'ai_opportunities': [
            'AI handles availability inquiries and bookings 24/7',
            'Automated pre-arrival emails with check-in info and upsell offers',
            'Post-stay review requests and loyalty follow-ups sent automatically',
            'AI concierge answers guest questions in real time via chat',
        ],
        'pitch': (
            "Hey {name}, hospitality businesses often leave bookings and upsells "
            "on the table simply because there's no one available to respond at night. "
            "I build AI concierge systems that handle inquiries, bookings, "
            "and guest follow-ups around the clock. "
            "Can I show you a quick demo this week?"
        ),
    },
]

# ── DEFAULT FALLBACK ─────────────────────────────────────────────────────
DEFAULT_TYPE = {
    'industry': 'Professional Services',
    'pain_points': [
        'Leads fall through the cracks due to slow or inconsistent follow-up',
        'Staff spend hours on repetitive admin, emails, and scheduling',
        'Customer inquiries go unanswered outside business hours',
        'No automated system to re-engage past clients or warm leads',
    ],
    'ai_opportunities': [
        'AI agent responds to every inquiry instantly — 24/7',
        'Automated follow-up sequences that nurture leads over time',
        'AI handles scheduling, reminders, and intake without staff',
        'Smart re-engagement campaigns for past clients on autopilot',
    ],
    'pitch': (
        "Hey {name}, most businesses lose leads simply because follow-up is slow "
        "and inconsistent. "
        "I help companies automate their lead response, client follow-up, "
        "and repetitive admin using AI agents — "
        "so your team focuses on the work that actually grows revenue. "
        "Could I show you how in a quick 15-minute call?"
    ),
}


def _detect_type(business_info):
    """Match keywords against scraped text AND the URL. Returns the best matching type dict."""
    text = ' '.join([
        business_info.get('url', ''),           # URL checked first — fast brand match
        business_info.get('name', ''),
        business_info.get('description', ''),
        business_info.get('content', '')[:1000],
    ]).lower()

    best_match = None
    best_score = 0
    for btype in BUSINESS_TYPES:
        score = sum(1 for kw in btype['keywords'] if kw in text)
        if score > best_score:
            best_score = score
            best_match = btype

    return best_match if best_score >= 1 else None


def analyze_business(business_info):
    """
    Rule-based business analysis — no external API.
    Returns: { industry, pain_points, ai_opportunities, pitch_script }
    """
    matched = _detect_type(business_info)
    btype   = matched if matched else DEFAULT_TYPE

    name         = business_info.get('name', 'your business')
    pitch_script = btype['pitch'].format(name=name)

    # Enforce 90-word limit
    words = pitch_script.split()
    if len(words) > 90:
        pitch_script = ' '.join(words[:90]) + '...'

    return {
        'industry':         btype['industry'],
        'pain_points':      btype['pain_points'],
        'ai_opportunities': btype['ai_opportunities'],
        'pitch_script':     pitch_script,
    }
