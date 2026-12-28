from genkou_checker.finding import Finding, SEVERITY_FIX

RULE_NAME = "助詞の重なり"
PARTICLE = "助詞"


def check_particles(tokens):
    findings = []
    run = []
    for token in tokens:
        if run and _continues(run[-1], token):
            run.append(token)
            continue
        findings.extend(_finish(run))
        run = [token] if token.pos[0] == PARTICLE else []
    findings.extend(_finish(run))
    return findings


def _continues(last, token):
    return token.surface == last.surface and token.start == last.end


def _finish(run):
    if len(run) < 2:
        return []
    surface = run[0].surface
    message = f"助詞『{surface}』が重なっています。"
    return [Finding(run[0].start, run[-1].end, SEVERITY_FIX, RULE_NAME, message, surface)]