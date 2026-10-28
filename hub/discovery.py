"""Offline task facets for retrieval, separate from broad workflow templates.

Patterns describe reusable GTM artifacts and operations, never benchmark phrases.
Each group is required; alternatives within a regex are disjunctions. Associations
are subject-matter metadata, not execution or instruction-use approval.
"""
import re


# key: (capability, required evidence groups, ordered subject-matter references)
TASKS = {
    'copy-screening': ('messaging', [r'\b(?:email|outreach|copy|messages?)\b', r'\b(?:check|review|screen|scan|audit)\b', r'\b(?:words?|wording|copy|drafts?|phrases?|text|language|claims)\b'],
                       ['spam-word-checker']),
    'company-fit': ('icp', [r'\b(?:icp|ideal customer|firmographic|targeting|target market|company fit|account fit)\b|\bwhich (?:companies|organizations|businesses)\b|\btypes of (?:companies|businesses)\b|\b(?:segment|group)\s+(?:(?:potential|customer|target)\s+)?(?:accounts|companies)\b|\b(?:account|company level customer)\s+segments\b'],
                    ['icp-definer', 'icp-prompt-builder', 'icp-onboarding']),
    'buyer-roles': ('persona', [r'\b(?:personas?|buyer roles?|buyer profile|decision makers?|economic buyers?|champions?|end users?|purchasing committee|buying committee|target roles)\b'],
                    ['persona-definer']),
    'interview-insights': ('persona', [r'\b(?:transcripts?|interview notes|call notes|call recordings|discovery calls|verbatim|verbatims)\b',
                                      r'\b(?:analy[sz]e|synthesi[sz]e|themes?|insights?|quotes?|quotations?|pains?|objections?|feature requests?|code|report)\b'],
                           ['persona-insights-analysis', 'pain-identifier']),
    'campaign-angles': ('messaging', [r'\b(?:angles?|hooks?)\b', r'\b(?:campaign|outreach|messaging|subject|buyer|persona|audience|distinct|alternative)\b'],
                        ['campaign-angle-finder', 'campaign-copywriting', 'personalization-hooks']),
    'linkedin-messages': ('sequence', [r'\blinkedin\b', r'\b(?:messages?|opener|opening|follow ?ups?|sequence|cadence|dm|dms|connection)\b'],
                          ['linkedin-sequence', 'linkedin-outbound-angle', 'linkedin-campaign-complete']),
    'linkedin-angle': ('messaging', [r'\blinkedin\b', r'\b(?:profile|icebreaker|angle|hook)\b'],
                       ['linkedin-outbound-angle', 'personalization-hooks']),
    'event-timing': ('signals', [r'\b(?:triggers?|signals?|buying events?|purchase events?|buying intent|intent data|outreach timing|timing outreach|new leadership|newly appointed|new .{0,25}leader|just raised|raised capital|funding|series a|job changes?|changed jobs)\b|\b(?:when|time)\b.{0,35}\b(?:reach out|contact|outreach)\b'],
                     ['trigger-finder', 'buying-signals-6']),
    'hiring-problems': ('hiring', [r'\b(?:hiring|job posts?|job postings?|job openings?|recruiting|vacancies)\b'],
                        ['spot-companies-hiring-for-specific-problems', 'trigger-finder', 'clay-buying-signals-5']),
    'campaign-diagnosis': ('analytics', [r'\b(?:campaign|outbound|email|replies|reply|sent|delivered|opens|meetings)\b',
                                        r'\b(?:diagnos\w*|underperform\w*|metrics?|stats|statistics|results|performance|numbers|totals|funnel|weakest|dropped|almost no)\b'],
                           ['outbound-analyst', 'email-metrics-benchmarks', 'closed-loop-analytics-upgrade']),
    'controlled-test': ('experiments', [r'\b(?:experiments?|a b test|ab test|split test|controlled test|single variable|stopping rule)\b|\btest\b.{0,55}\b(?:constant|fixed|two subject|two variants|keeping|holding)\b'],
                        ['experiment-design', 'ab-test-setup']),
    'revenue-process': ('crm', [r'\b(?:revops|revenue operations|lifecycle|routing|mql|sql|lead scoring|lead ownership|lead qualification|handoff|hand off|pipeline stages?|deal desk)\b'],
                        ['revops', 'full-crm']),
    'email-copy': ('messaging', [r'\b(?:emails?|copy|copywriting|personalized messages|outbound content)\b', r'\b(?:write|draft|personalized|personalised|copywriting|templates?|prepare)\b'],
                   ['campaign-copywriting', 'spam-word-checker', 'personalization-hooks', 'sdr-outbound-rules']),
    'sequence-architecture': ('sequence', [r'\b(?:sequence|cadence|touchpoints?|multi touch)\b', r'\b(?:channels?|spacing|structure|architecture|design|lay out|plan|build)\b'],
                              ['outbound-campaign-architect', 'campaign-copywriting', 'full-sequence']),
    'duplicate-data': ('quality', [r'\b(?:duplicates?|deduplicat\w*|double contacts|dirty crm)\b'],
                       ['crm-duplicate-detector', 'list-quality-scorecard']),
    'sender-health': ('deliverability', [r'\b(?:deliverability|spf|dkim|dmarc|inbox placement|domain health|bounces?|spam)\b'],
                      ['email-deliverability-audit', 'deliverability-incident-response', 'ms-cold-email-domain-health-check']),
    'phone-script': ('sequence', [r'\b(?:cold call|phone script|missed appointment|no show)\b'],
                     ['cold-call-scripts', 'sdr-outbound-rules']),
    'account-enrichment': ('enrichment', [r'\b(?:enrich\w*|waterfall|append data|fill missing)\b'],
                           ['enrich-accounts-with-contacts-and-emails', 'deepline-agent-light', 'ms-email-waterfall']),
    'clay-workflow': ('clay', [r'\b(?:clay|claygent)\b'],
                      ['the-clay-expert', 'clay-enrichment-9step', 'clay-buying-signals-5']),
    'service-offer': ('service', [r'\b(?:service package|service packaging|consulting service|gtm service|scope exclusions)\b'],
                      ['offer-definer', 'sales-playbook', 'pricing-strategy']),
    'email-verification': ('verification', [r'\b(?:verify|validate|verification|validation)\b', r'\b(?:emails?|addresses)\b'],
                           ['ms-verify-email', 'ms-email-waterfall']),
    'social-content': ('content', [r'\b(?:social content|linkedin posts?|content calendar|content planning)\b'],
                       ['social-content', 'the-linkedin-creator', 'content-eval']),
    'paid-campaign': ('paid', [r'\b(?:paid ads|paid advertising|linkedin ads|ad creative)\b'],
                      ['paid-ads', 'ad-creative', 'the-linkedin-ads-strategist']),
    'crm-sync': ('crm', [r'\b(?:sync|synchroni[sz]\w*|push|map fields)\b', r'\b(?:crm|hubspot|salesforce|pipedrive|contacts)\b'],
                 ['full-crm', 'revops', 'crm-duplicate-detector']),
}

# These methods supply different artifacts, despite coarse Phase 2 overlap links.
# Other related variants can still be deferred to avoid padding the top results.
COMPLEMENTS = {'email-copy': {'spam-word-checker'},'campaign-diagnosis': {'email-metrics-benchmarks'},
               'event-timing': {'buying-signals-6'},
               'linkedin-messages': {'linkedin-outbound-angle'}}


def normalized(text):
    return ' '.join(re.findall(r'[a-z0-9]+', text.casefold()))


def requested_match(pattern, text):
    """Ignore simple negation and explicitly completed background artifacts.

This is deliberately bounded clause handling, not a general language parser.
Do not interpret 'no replies' as negating a request to diagnose performance.
"""
    for match in re.finditer(pattern, text):
        before = text[max(0, match.start() - 65):match.start()]
        after = text[match.end():match.end() + 30]
        excluded = re.search(r'\b(?:not|without|do not|don t|already have|already defined)\s+'
                             r'(?:(?:need|want|create|build|define|use|any|a|an|the|our)\s+){0,3}$', before)
        complete = re.match(r'\s+(?:is|are)\s+(?:already\s+)?(?:fixed|defined|decided|complete)\b', after)
        if not excluded and not complete:
            return match
    return None


def task_matches(request):
    text = normalized(request)
    matched = {}
    for key, (_, groups, _) in TASKS.items():
        evidence = [requested_match(pattern, text) for pattern in groups]
        if all(evidence):
            matched[key] = [item.group() for item in evidence]
    # A transcript-derived report is more specific than a persona mentioned in it.
    if 'interview-insights' in matched:
        matched.pop('buyer-roles', None)
    # Fixed offer/list context is not a request to redesign the offer or list.
    if 'controlled-test' in matched and not re.search(r'\b(?:then|also|and then)\b', text):
        matched.pop('email-copy', None)
        matched.pop('campaign-angles', None)
    if 'linkedin-messages' in matched:
        matched.pop('email-copy', None)
    if 'clay-workflow' in matched:
        matched.pop('account-enrichment', None)
    if re.search(r'\bspam word checker\b', text):
        matched['copy-screening'] = ['spam word checker']
    if 'copy-screening' in matched:
        if re.search(r'\bspam triggers?\b', text):
            matched.pop('event-timing', None)
        # Copy wording is not DNS/sender infrastructure. Explicit DNS work stays.
        if not re.search(r'\b(?:spf|dkim|dmarc|domain|bounces?|inbox placement)\b', text):
            matched.pop('sender-health', None)
        if not re.search(r'\b(?:write|draft|create)\b', text) or re.search(r'\bdo not (?:write|draft)\b', text):
            matched.pop('email-copy', None)
    return matched


def subject_affinities(matches):
    """Keep independently requested tasks; do not add scores for repeated synonyms.

One primary method per task receives a relevance tier; complements stay below
that tier even with long metadata. Diagnostic/signal work precedes drafting;
company fit precedes roles. Explicit coordinated tasks remain independently ranked.
"""
    priority = ['campaign-diagnosis', 'revenue-process', 'interview-insights',
                'controlled-test', 'hiring-problems', 'event-timing', 'company-fit',
                'buyer-roles', 'linkedin-messages', 'linkedin-angle', 'campaign-angles',
                'duplicate-data', 'copy-screening', 'sender-health', 'phone-script', 'email-copy',
                'sequence-architecture', 'clay-workflow', 'account-enrichment',
                'service-offer', 'email-verification', 'social-content',
                'paid-campaign', 'crm-sync']
    if 'email-copy' in matches and 'copy-screening' in matches:
        priority.remove('email-copy')
        priority.insert(priority.index('copy-screening'), 'email-copy')
    affinities = {}
    for order, task in enumerate(sorted(matches, key=priority.index)):
        _, _, preferred = TASKS[task]
        for rank, name in enumerate(preferred):
            points = (max(80, 140 - 22 * order) if rank == 0 else 55 - 8 * (rank - 1))
            # Keep complementary task primaries ahead of background references;
            # cap all associations rather than summing repeated synonym hits.
            if name not in affinities or points > affinities[name][0]:
                affinities[name] = (points, task, rank == 0 or name in COMPLEMENTS.get(task, set()))
    return affinities
