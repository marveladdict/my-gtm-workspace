"""Bounded explicit requirement conflicts, not general language inference."""
import re


def conflicts(request):
    text = request.casefold().replace("don't", 'do not')
    # Discussing quoted instructions is not asking to perform those instructions.
    if re.match(r'\s*(?:explain|compare|analy[sz]e a past|write a report explaining)\b', text):
        return []
    # Remove only the alternative clause, not unrelated requirements after it.
    text = re.sub(r'\beither\b[^.;]*\bor\b[^.;]*(?:[.;]|$)', ' ', text)
    text = re.sub(r'[^.;]*\bif\b[^.;]*[;,]\s*otherwise\b[^.;]*(?:[.;]|$)', ' ', text)
    text = re.sub(r'[\u2010-\u2015-]', ' ', text)
    words = ('zero one two three four five six seven eight nine ten eleven twelve '
             'thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty').split()
    numbers = {word: str(number) for number, word in enumerate(words)}
    text = re.sub(r'\b(at most|at least|maximum of|minimum of)\s+(' + '|'.join(words) + r')\b',
                  lambda m: m.group(1) + ' ' + numbers[m.group(2)], text)
    found = []

    def positive(pattern):
        for match in re.finditer(pattern, text):
            if not re.search(r'(?:do not|never|not)\s+(?:(?:also|ever)\s+)?$', text[max(0, match.start()-30):match.start()]):
                return match.group()
        return None

    def add(code, required, prohibited, explanation):
        if required and prohibited:
            found.append({'code': code, 'requirements': [required, prohibited], 'explanation': explanation})

    add('email_output', positive(r'\b(?:write|draft|compose|generate|create)\b.{0,30}\b(?:emails?|email copy|email text|email templates?)\b'),
        re.search(r'\b(?:do not|never)\s+(?:write|draft|compose|generate|create|produce)\b.{0,25}\b(?:emails?|email text|email copy|messages?)\b', text),
        'Email text is required and its production is explicitly prohibited.')
    add('persona_output', positive(r'\b(?:create|define|build|generate)\b.{0,25}\b(?:buyer personas?|buyer roles?)\b'),
        re.search(r'\b(?:do not|never)\s+(?:define|create|select)\b.{0,20}\b(?:buyer roles?|personas?)\b', text),
        'Defining buyer roles is required for the requested persona and explicitly prohibited.')
    add('account_targeting', positive(r'\b(?:define|build|create|generate)\b.{0,15}\bicp\b'),
        re.search(r'\b(?:do not select any target company types|excluding all account targeting decisions)\b', text),
        'An ICP requires company targeting decisions, which the request excludes.')
    send = positive(r'\b(?:send|launch|publish|post)\b.{0,40}\b(?:emails?|messages?|linkedin|campaign)\b')
    no_account = re.search(r'\b(?:without accessing|never access|never connect to)\s+(?:any |an? )?(?:external )?accounts?\b', text)
    add('external_execution', send, no_account,
        'Sending or launching through the requested channel needs account access, which is prohibited. Drafting alone remains available.')
    single = positive(r'\b(?:single variable|one factor)\b.{0,30}\b(?:experiment|test)\b')
    change = re.search(r'\bchang(?:e|es|ing)\b(.{0,100})', text)
    if single and change and re.search(r'\b(?:simultaneously|at once|together)\b', change.group()):
        variables = re.split(r'\b(?:while|keeping|holding|with)\b', change.group(1))[0]
        count = sum(bool(re.search(pattern, variables)) for pattern in
                    (r'\baudience\b', r'\boffer\b', r'\b(?:timing|send time)\b', r'\b(?:subject|opener|body)\b'))
        if count > 1:
            add('experiment_factors', single, change.group(),
                'A single-factor test cannot change multiple independent factors simultaneously.')
    verification = positive(r'\b(?:verify|validate)\b.{0,25}\breal emails?\b|\bverify real email deliverability\b')
    offline = re.search(r'\b(?:entirely )?offline\b', text)
    proof = positive(r'\b(?:claim|report|confirm)\b.{0,45}\b(?:deliverable|confirmed valid|valid addresses)\b')
    add('offline_deliverability_proof', verification and proof, offline,
        'Offline text work cannot establish current deliverability of real mailboxes. Choose a conceptual plan or separately approved live verification.')
    maxima = re.findall(r'\b(?:at most|maximum of|limit (?:the )?(?:sequence|cadence) to)\s+(\d+)\s+(steps?|touchpoints?|messages?)\b', text)
    minima = re.findall(r'\b(?:at least|minimum of)\s+(\d+)\s+(steps?|touchpoints?|messages?)\b', text)
    for maximum, unit in maxima:
        for minimum, other in minima:
            if unit.rstrip('s') == other.rstrip('s') and int(minimum) > int(maximum):
                add('inverted_bounds', f'at least {minimum} {other}', f'at most {maximum} {unit}',
                    'The required minimum exceeds the permitted maximum for the same quantity.')
    for item in found:
        item['requirements'] = [r.group() if hasattr(r, 'group') else r for r in item['requirements']]
    return found
