"""Explainable opportunity evidence, not an exhaustive industry ontology."""
import re

PATTERNS = {
    'retail': r'online(?:\s+\w+){0,3}\s+shopping|retail|e-commerce|marketplace|electronics|fashion',
    'grocery': r'grocer(?:y|ies)|daily essentials|quick commerce',
    'food': r'food delivery|meal delivery|restaurant meals|restaurant orders|meal orders|food orders',
    'payments': r'upi|digital payments|payment platforms?|payment providers?|fintech|payments',
    'banking': r'bank(?:ing|s)?|credit unions?|financial institutions',
    'vehicle': r'vehicles?|motorcycles?|electric scooters?|automotive',
    'finance': r'vehicle financing|vehicle loans|auto loans|emi|installments?|credit cards?',
    'restaurant': r'restaurants?',
}

def has(text, pattern):
    return bool(re.search(r'\b(?:' + pattern + r')\b', text, re.I))

def detect_capabilities(text):
    return {k for k, p in PATTERNS.items() if has(text, p)}

def opportunity_evidence(post, industry, interests, author_industry=''):
    topics = detect_capabilities(post)
    roles = detect_capabilities(industry)
    interests = detect_capabilities(interests)
    profile = roles | interests
    author = detect_capabilities(author_industry)
    direct, possible = [], []
    def add(condition, reason):
        if condition:
            direct.append(reason)
    promo = has(post, r'cashback|discounts?|offers?|campaign|promotions?')
    delivery = has(post, r'delivery|fulfill(?:ment)?|logistics')
    finance = 'finance' in topics
    payment = 'payments' in topics
    # A service provider and its potential customer have complementary roles.
    add('grocery' in topics and delivery and ('grocery' in roles or ('food' in roles and 'grocery' in profile)), 'Grocery fulfillment capability')
    add('food' in topics and delivery and 'food' in roles, 'Meal delivery capability')
    add('retail' in topics and (promo or finance) and 'retail' in roles, 'Retail channel for shopping promotion')
    add(payment and (promo or has(post, r'integration|partnership')) and 'payments' in roles and 'payments' not in author, 'Payment integration for merchant campaign')
    add(payment and promo and 'payments' in author and bool(roles & {'retail','food','grocery'}) and bool(topics & profile & {'retail','food','grocery'}), 'Merchant channel for payment promotion')
    add(finance and 'vehicle' in topics and 'banking' in roles and 'vehicle' in profile, 'Vehicle financing interests at a financial institution')
    add(finance and 'banking' in author and 'vehicle' in topics and 'vehicle' in roles, 'Vehicle merchant for financing campaign')
    # Evaluate financing and payment roles independently in multi-service campaigns.
    card = has(post, r'credit cards?|card issuers?|card-linked|cardholders?')
    installment = has(post, r'emi|installments?|instalments?|buy now pay later')
    merchant_scope = topics & {'retail', 'food', 'grocery', 'vehicle', 'restaurant'}
    add(card and promo and 'banking' in roles and 'banking' not in author,
        'Card issuer for credit card promotion')
    add(installment and bool(merchant_scope) and 'banking' in roles and 'banking' not in author,
        'Financial institution for installment purchase campaign')
    add(installment and 'banking' in author and bool(roles & merchant_scope),
        'Merchant in explicitly mentioned installment purchase category')
    add(installment and 'banking' in author and payment and 'payments' in roles,
        'Payment platform for explicitly requested installment integration')
    add(card and promo and 'banking' in author and bool(roles & merchant_scope & {'food','grocery'}),
        'Merchant in explicitly mentioned card promotion category')
    general_emi = finance and has(post, r'emi|installments?') and 'vehicle' not in topics and 'banking' in author
    add(general_emi and 'retail' in roles and 'retail' in topics, 'Retail installment payment opportunity')
    if (finance or payment) and promo and roles & {'payments','food','grocery'}:
        possible.append('Possible payment or merchant integration; requires a concrete link to campaign scope')
    if general_emi and roles & {'payments','food','grocery','vehicle'}:
        possible.append('Potential installment integration; eligibility and commercial fit need confirmation')
    # Negative or restrictive wording is handled upstream; avoid boosting ambiguous negations.
    if has(post, r'not|excluding|except|without|cancelled|canceled|discontinued|no longer'):
        direct = []
    return {'topics': sorted(topics), 'profile': sorted(profile), 'direct': direct, 'possible': possible}
