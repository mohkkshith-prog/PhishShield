import math
import json
import re

raw_data = [
    # Phishing / Malicious Samples (Label = 1)
    ("http://bit.ly/bescom-bill-pay.xyz electricity will be disconnected tonight call officer urgently", 1),
    ("http://cbi-investigation-portal.top official summons under digital arrest by cbi mumbai police", 1),
    ("http://tinyurl.com/sbi-kyc-mandate.icu state bank account blocked kyc suspended pan card update", 1),
    ("http://bit.ly/daily-earning-tasks.club congratulations you won part-time job 5000 daily telegram task", 1),
    ("http://incometax-refund-gov.xyz tax refund approved click here immediate action required", 1),
    ("http://cutt.ly/india-post-tracking.buzz download apk file to update delivery address", 1),
    ("http://192.168.1.105/login-sbi-online.cc account will be blocked verify now or face legal", 1),
    ("http://tinyurl.com/bescom-power-restore.tk power supply will be cut off immediate action required", 1),
    ("http://karnataka-police-notice.xyz/verify digital arrest cyber crime branch call officer urgently", 1),
    ("http://sbi-card-reward-points.club/redeem congratulations you won lottery winner click link", 1),
    ("http://airtel-5g-sim-update.top/kyc kyc suspended within 24 hours call officer urgently", 1),
    ("http://hdfc-netbanking-alert.icu/login account will be blocked pan card update required", 1),
    ("http://post-office-delivery.buzz/track-consignment apk file download to track parcel", 1),
    ("http://earn-from-home-amazon.club/apply part-time job 5000 daily telegram task bonus", 1),
    ("http://police-cyber-cell-notice.xyz/court-summons digital arrest cbi warrant", 1),
    ("http://electricity-bill-clearance.tk/pay power supply will be cut off tonight", 1),
    ("http://bit.ly/itr-refund-claim-2026.xyz refund approved click here transfer money", 1),
    ("http://pan-aadhar-linkage.top/verify account will be blocked kyc suspended", 1),
    ("http://fast-loan-approval-5min.xyz/apply instant loan approved immediate action required", 1),
    ("http://cbi-digital-arrest-court.icu/hearing digital arrest mumbai police summons", 1),

    # Legitimate / Benign Samples (Label = 0)
    ("https://vtu.ac.in/en/examination-results vtu practical lab internal evaluation for data structures", 0),
    ("https://landrecords.karnataka.gov.in/service view land revenue records directly through bhoomi", 0),
    ("https://vahan.parivahan.gov.in/nrservices/faces/user/citizen/citizenlogin.xhtml vehicle registration portal", 0),
    ("https://www.amazon.in/dp/B08N5WRWNW your amazon order computer networking out for delivery", 0),
    ("https://app.joinsuperset.com/launchpad campus recruitment placement drives registration portal", 0),
    ("https://github.com/torvalds/linux linux kernel source tree and git repository commits", 0),
    ("https://docs.google.com/forms/d/e/1FAIpQLS title submission form for community project", 0),
    ("https://swayam.gov.in/nc_details/NPTEL online certification courses and lecture schedule", 0),
    ("https://www.irctc.co.in/nget/train-search train ticket reservation confirmed pnr status", 0),
    ("https://scholarships.gov.in national scholarship portal application verification status", 0),
    ("https://stackoverflow.com/questions/11227809 how to implement trie in java swing", 0),
    ("https://en.wikipedia.org/wiki/Logistic_regression statistical model used for binary classification", 0),
    ("https://web.whatsapp.com connect phone to use whatsapp on personal computer browser", 0),
    ("https://outlook.office.com/mail college email communication portal login", 0),
    ("https://incometax.gov.in/iec/foportal official portal of income tax department government of india", 0),
    ("https://bescom.karnataka.gov.in bangalore electricity supply company official portal", 0),
    ("https://ksp.karnataka.gov.in karnataka state police official citizen portal", 0),
    ("https://www.onlinesbi.sbi state bank of india corporate internet banking login", 0),
    ("https://www.hdfcbank.com personal banking services loans and fixed deposits", 0),
    ("https://adoptium.net/temurin/releases download openjdk binaries for java development", 0)
]

SUSPICIOUS_TLDS = {"xyz", "top", "buzz", "club", "tk", "cf", "ml", "cc", "icu", "vip", "work"}
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "cutt.ly", "is.gd", "rb.gy", "goo.by", "ow.ly"}
GOV_EDU_TLDS = {".gov.in", ".nic.in", ".ac.in", ".edu.in", ".gov", ".mil", ".edu"}
URGENCY_KEYWORDS = ["immediate", "urgently", "disconnected", "cut off", "blocked", "suspended", "action required"]
IMPERSONATION_KEYWORDS = ["cbi", "police", "arrest", "kyc", "bank", "tax", "apk", "lottery", "won", "5000 daily"]

URL_REGEX = re.compile(r'\b((?:https?://)?(?:www\.)?([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})(/[^s]*)?)\b', re.IGNORECASE)
IP_REGEX = re.compile(r'https?://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}')

def extract_features(text):
    text_lower = text.lower()
    url_match = URL_REGEX.search(text)
    url_str = url_match.group(1) if url_match else ""
    raw_host = url_match.group(2).lower() if url_match else ""

    f1_url_length = min(1.0, len(url_str) / 85.0) if url_str else 0.0
    host_dots = raw_host.count('.')
    f2_dot_count = min(1.0, max(0, host_dots - 1) / 3.0) if raw_host else 0.0
    f3_hyphen_count = min(1.0, raw_host.count('-') / 3.0) if raw_host else 0.0
    f4_has_ip = 1.0 if IP_REGEX.search(text) else 0.0

    f5_is_shortener = 0.0
    for shortener in SHORTENERS:
        if raw_host == shortener or raw_host.endswith("." + shortener):
            f5_is_shortener = 1.0
            break

    f6_suspicious_tld = 0.0
    last_dot = raw_host.rfind('.')
    if last_dot != -1:
        tld = raw_host[last_dot + 1:]
        if tld in SUSPICIOUS_TLDS:
            f6_suspicious_tld = 1.0

    parts = raw_host.split('.') if raw_host else []
    f7_subdomain_depth = min(1.0, max(0, len(parts) - 2) / 3.0)

    digits = sum(c.isdigit() for c in raw_host)
    letters = sum(c.isalpha() for c in raw_host)
    f8_digit_ratio = min(1.0, (digits / (letters + 1)) * 2.0)

    urgency_hits = sum(1 for kw in URGENCY_KEYWORDS if kw in text_lower)
    f9_urgency_score = min(1.0, urgency_hits / 2.0)

    impersonation_hits = sum(1 for kw in IMPERSONATION_KEYWORDS if kw in text_lower)
    f10_impersonation_score = min(1.0, impersonation_hits / 3.0)

    # Feature 11: Official Government / Academic Institution Credential (Negative weight)
    f11_is_gov = 1.0 if any(raw_host.endswith(gtld) for gtld in GOV_EDU_TLDS) else 0.0

    return [
        f1_url_length, f2_dot_count, f3_hyphen_count, f4_has_ip, f5_is_shortener,
        f6_suspicious_tld, f7_subdomain_depth, f8_digit_ratio, f9_urgency_score, f10_impersonation_score,
        f11_is_gov
    ]

def sigmoid(z):
    z = max(-50.0, min(50.0, z))
    return 1.0 / (1.0 + math.exp(-z))

def train_logistic_regression():
    X = [extract_features(sample[0]) for sample in raw_data]
    y = [sample[1] for sample in raw_data]
    num_samples = len(X)
    num_features = len(X[0])

    weights = [0.0] * num_features
    bias = -0.5
    learning_rate = 0.3
    epochs = 400

    for epoch in range(epochs):
        dw = [0.0] * num_features
        db = 0.0
        for i in range(num_samples):
            z = bias + sum(weights[j] * X[i][j] for j in range(num_features))
            p = sigmoid(z)
            error = p - y[i]
            for j in range(num_features):
                dw[j] += error * X[i][j]
            db += error

        for j in range(num_features):
            weights[j] -= learning_rate * (dw[j] / num_samples)
        bias -= learning_rate * (db / num_samples)

    tp = fp = tn = fn = 0
    for i in range(num_samples):
        z = bias + sum(weights[j] * X[i][j] for j in range(num_features))
        p = sigmoid(z)
        pred = 1 if p >= 0.5 else 0

        if y[i] == 1 and pred == 1: tp += 1
        elif y[i] == 0 and pred == 1: fp += 1
        elif y[i] == 0 and pred == 0: tn += 1
        elif y[i] == 1 and pred == 0: fn += 1

    accuracy = (tp + tn) / num_samples * 100
    precision = (tp / (tp + fp) * 100) if (tp + fp) > 0 else 0
    recall = (tp / (tp + fn) * 100) if (tp + fn) > 0 else 0
    f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

    print("================================================================================")
    print("  PHISHSHIELD: ML LOGISTIC REGRESSION TRAINING & BENCHMARK")
    print("================================================================================")
    print(f"  • Classification Accuracy : {accuracy:.1f}%")
    print(f"  • Precision (Phishing)    : {precision:.1f}%")
    print(f"  • Recall (Sensitivity)    : {recall:.1f}%")
    print(f"  • F1-Score                : {f1:.1f}%")
    print(f"\n  CONFUSION MATRIX: TP={tp}, FP={fp}, FN={fn}, TN={tn}")
    print(f"  Bias (w0) = {bias:+.4f}")
    feature_names = [
        "x1: URL Length", "x2: Host Dot Count", "x3: Hyphen Count", "x4: Has IP Address",
        "x5: Is Shortener (bit.ly)", "x6: Suspicious TLD (.xyz/.top)", "x7: Subdomain Depth",
        "x8: Digit Ratio", "x9: Urgency Score", "x10: Impersonation Score", "x11: Official Gov/Edu TLD"
    ]
    for name, w in zip(feature_names, weights):
        print(f"  {name:<32} : Weight = {w:+.4f}")

    return weights, bias

if __name__ == "__main__":
    train_logistic_regression()
