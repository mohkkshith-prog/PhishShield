import javax.swing.*;
import javax.swing.border.EmptyBorder;
import java.awt.*;
import java.awt.datatransfer.*;
import java.util.*;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

// =========================================================================
// 1. DATA STRUCTURE LAYER: Trie (Prefix Tree) for Multi-Keyword Extraction
// =========================================================================
class TrieNode {
    Map<Character, TrieNode> children = new HashMap<>();
    boolean isEndOfWord = false;
    String matchedPhrase = "";
    int threatWeight = 10;
}

class ScamKeywordTrie {
    private final TrieNode root = new TrieNode();

    public void insert(String phrase, int weight) {
        TrieNode current = root;
        String lower = phrase.toLowerCase().trim();
        for (char ch : lower.toCharArray()) {
            current.children.putIfAbsent(ch, new TrieNode());
            current = current.children.get(ch);
        }
        current.isEndOfWord = true;
        current.matchedPhrase = phrase;
        current.threatWeight = weight;
    }

    public List<MatchedTrigger> searchPatterns(String text) {
        List<MatchedTrigger> matches = new ArrayList<>();
        String lower = text.toLowerCase();

        for (int i = 0; i < lower.length(); i++) {
            TrieNode current = root;
            int j = i;
            while (j < lower.length() && current.children.containsKey(lower.charAt(j))) {
                current = current.children.get(lower.charAt(j));
                if (current.isEndOfWord) {
                    matches.add(new MatchedTrigger(current.matchedPhrase, current.threatWeight));
                }
                j++;
            }
        }
        return matches;
    }
}

class MatchedTrigger {
    final String phrase;
    final int weight;

    public MatchedTrigger(String phrase, int weight) {
        this.phrase = phrase;
        this.weight = weight;
    }
}

// =========================================================================
// 2. FEATURE EXTRACTION PIPELINE: 11-Dimensional Feature Vector (x_1 ... x_11)
// =========================================================================
class FeatureVector {
    final double[] values;
    final List<String> explanations;
    final boolean isOfficialGovEdu;

    public FeatureVector(double[] values, List<String> explanations, boolean isOfficialGovEdu) {
        this.values = values;
        this.explanations = explanations;
        this.isOfficialGovEdu = isOfficialGovEdu;
    }
}

class FeatureExtractor {
    private static final Set<String> SUSPICIOUS_TLDS = new HashSet<>(
            Arrays.asList("xyz", "top", "buzz", "club", "tk", "cf", "ml", "cc", "icu", "vip", "work")
    );
    private static final Set<String> URL_SHORTENERS = new HashSet<>(
            Arrays.asList("bit.ly", "tinyurl.com", "t.co", "cutt.ly", "is.gd", "rb.gy", "goo.by", "ow.ly")
    );

    // Protected Institutional Domains that cannot be commercially registered by scammers
    private static final Set<String> TRUSTED_INSTITUTIONAL_TLDS = new HashSet<>(
            Arrays.asList(".gov.in", ".nic.in", ".ac.in", ".edu.in", ".gov", ".mil", ".edu")
    );

    private static final Pattern URL_PATTERN = Pattern.compile(
            "\\b((?:https?://)?(?:www\\.)?([a-zA-Z0-9.-]+\\.[a-zA-Z]{2,})(/[^\\s]*)?)\\b",
            Pattern.CASE_INSENSITIVE
    );
    private static final Pattern IP_PATTERN = Pattern.compile("https?://\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}");

    public static FeatureVector extract(String text, List<MatchedTrigger> triggers) {
        double[] x = new double[11];
        List<String> notes = new ArrayList<>();
        String lower = text.toLowerCase();

        Matcher m = URL_PATTERN.matcher(text);
        String urlStr = "";
        String host = "";

        if (m.find()) {
            urlStr = m.group(1);
            host = m.group(2).toLowerCase();
        }

        // x1: URL Length (normalized: >85 chars gives 1.0)
        x[0] = urlStr.isEmpty() ? 0.0 : Math.min(1.0, urlStr.length() / 85.0);
        if (x[0] > 0.7) notes.add(String.format("x1 (URL Length): Elevated length detected (%d chars, val=%.2f)", urlStr.length(), x[0]));

        // x2: Dot Count in Host (Only count dots in the domain name, not query params)
        long hostDots = host.chars().filter(ch -> ch == '.').count();
        x[1] = Math.min(1.0, Math.max(0, hostDots - 1) / 3.0);
        if (hostDots >= 3) notes.add(String.format("x2 (Host Dot Count): Multi-level domain nesting (%d dots, val=%.2f)", hostDots, x[1]));

        // x3: Hyphen Count in Hostname
        long hyphens = host.chars().filter(ch -> ch == '-').count();
        x[2] = Math.min(1.0, hyphens / 3.0);
        if (hyphens >= 2) notes.add(String.format("x3 (Hyphen Count): Multiple domain hyphens (%d hyphens, val=%.2f)", hyphens, x[2]));

        // x4: Presence of Raw IP Address
        x[3] = IP_PATTERN.matcher(text).find() ? 1.0 : 0.0;
        if (x[3] == 1.0) notes.add("x4 (IP Address): Direct numerical IP host detected (val=1.0)");

        // x5: Obfuscated URL Shortener
        x[4] = 0.0;
        for (String shortener : URL_SHORTENERS) {
            if (host.equals(shortener) || host.endsWith("." + shortener)) {
                x[4] = 1.0;
                notes.add(String.format("x5 (URL Shortener): Masked link shortener identified ('%s', val=1.0)", shortener));
                break;
            }
        }

        // x6: High-Risk Deceptive TLD
        x[5] = 0.0;
        int lastDot = host.lastIndexOf('.');
        if (lastDot != -1 && lastDot < host.length() - 1) {
            String tld = host.substring(lastDot + 1);
            if (SUSPICIOUS_TLDS.contains(tld)) {
                x[5] = 1.0;
                notes.add(String.format("x6 (Suspicious TLD): High-risk domain extension ('.%s', val=1.0)", tld));
            }
        }

        // x7: Subdomain Depth
        String[] parts = host.split("\\.");
        x[6] = Math.min(1.0, Math.max(0, parts.length - 2) / 3.0);

        // x8: Digit-to-Letter Ratio in Domain
        long digits = host.chars().filter(Character::isDigit).count();
        long letters = host.chars().filter(Character::isLetter).count();
        x[7] = Math.min(1.0, (digits / (double) (letters + 1)) * 2.0);
        if (x[7] > 0.4) notes.add(String.format("x8 (Digit Ratio): Excessive numerical characters in host (val=%.2f)", x[7]));

        // x9: Coercive Urgency Score (Derived from Trie triggers)
        double urgencyPoints = 0;
        for (MatchedTrigger mt : triggers) {
            if (mt.phrase.contains("disconnect") || mt.phrase.contains("cut off") ||
                mt.phrase.contains("urgent") || mt.phrase.contains("blocked") ||
                mt.phrase.contains("suspended") || mt.phrase.contains("immediate")) {
                urgencyPoints += mt.weight;
            }
        }
        x[8] = Math.min(1.0, urgencyPoints / 60.0);
        if (x[8] > 0.3) notes.add(String.format("x9 (Urgency Index): Psychological coercion words detected (val=%.2f)", x[8]));

        // x10: Authority Impersonation Score (Derived from Trie triggers)
        double authorityPoints = 0;
        for (MatchedTrigger mt : triggers) {
            if (mt.phrase.contains("cbi") || mt.phrase.contains("police") ||
                mt.phrase.contains("arrest") || mt.phrase.contains("kyc") ||
                mt.phrase.contains("tax") || mt.phrase.contains("apk") ||
                mt.phrase.contains("5000 daily") || mt.phrase.contains("telegram")) {
                authorityPoints += mt.weight;
            }
        }
        x[9] = Math.min(1.0, authorityPoints / 60.0);
        if (x[9] > 0.3) notes.add(String.format("x10 (Impersonation Index): Fraudulent authority keywords (val=%.2f)", x[9]));

        // =========================================================================
        // x11: Verified Institutional & Government Domain Credential (CRITICAL FIX)
        // =========================================================================
        boolean isGovEdu = false;
        for (String trustedTLD : TRUSTED_INSTITUTIONAL_TLDS) {
            if (host.endsWith(trustedTLD)) {
                isGovEdu = true;
                break;
            }
        }
        x[10] = isGovEdu ? 1.0 : 0.0;
        if (isGovEdu) {
            notes.add(String.format("x11 (Institutional Verification): Authenticated National Government / Educational Domain ('%s')", host));
        }

        return new FeatureVector(x, notes, isGovEdu);
    }
}

// =========================================================================
// 3. MACHINE LEARNING ENGINE: Logistic Regression Model (Sigmoid Classifier)
// =========================================================================
class LogisticRegressionClassifier {
    // Learned Bias (w0) and Feature Weights (w1 ... w11)
    private static final double BIAS = -3.85;
    private static final double[] WEIGHTS = {
            1.60,  // w1: URL Length
            1.20,  // w2: Host Dot Count
            2.20,  // w3: Hyphen Count
            3.50,  // w4: Has IP Address
            2.90,  // w5: Is Shortener
            3.75,  // w6: Suspicious TLD (.xyz, .top)
            1.50,  // w7: Subdomain Depth
            1.60,  // w8: Digit-to-Letter Ratio
            3.35,  // w9: Urgency Score
            3.55,  // w10: Impersonation Score
            -9.50  // w11: Official Government / Academic Institution Penalty (Strong Negative Weight)
    };

    public static double predictProbability(double[] x) {
        double z = BIAS;
        for (int i = 0; i < WEIGHTS.length; i++) {
            z += WEIGHTS[i] * x[i];
        }
        z = Math.max(-50.0, Math.min(50.0, z));
        return 1.0 / (1.0 + Math.exp(-z));
    }
}

// =========================================================================
// 4. COORDINATOR LAYER: PhishShieldMLAnalyzer
// =========================================================================
class PhishShieldMLAnalyzer {
    private final ScamKeywordTrie trie = new ScamKeywordTrie();

    public PhishShieldMLAnalyzer() {
        trie.insert("digital arrest", 40);
        trie.insert("cbi", 30);
        trie.insert("mumbai police", 30);
        trie.insert("cyber crime branch", 25);
        trie.insert("electricity will be disconnected", 40);
        trie.insert("power supply will be cut off", 40);
        trie.insert("kyc suspended", 35);
        trie.insert("account will be blocked", 35);
        trie.insert("pan card update", 25);
        trie.insert("lottery winner", 35);
        trie.insert("congratulations you won", 30);
        trie.insert("part-time job 5000 daily", 35);
        trie.insert("telegram task", 25);
        trie.insert("refund approved click here", 30);
        trie.insert("apk file", 25);
        trie.insert("immediate action required", 20);
        trie.insert("call officer urgently", 25);
        trie.insert("verify now or face legal", 35);
    }

    public MLAnalysisResult analyze(String text) {
        List<MatchedTrigger> triggers = trie.searchPatterns(text);
        FeatureVector fv = FeatureExtractor.extract(text, triggers);

        // Compute Machine Learning Probability P(Phishing | x)
        double probability = LogisticRegressionClassifier.predictProbability(fv.values);
        int percentageScore = (int) Math.round(probability * 100);

        String riskLevel;
        Color statusColor;

        if (percentageScore >= 60) {
            riskLevel = "HIGH RISK — MALICIOUS / PHISHING DETECTED";
            statusColor = new Color(220, 53, 69); // Red
        } else if (percentageScore >= 30) {
            riskLevel = "MODERATE CAUTION — SUSPICIOUS ARTIFACTS";
            statusColor = new Color(255, 152, 0); // Orange
        } else {
            riskLevel = "SAFE / LOW RISK — NO PHISHING PATTERNS";
            statusColor = new Color(25, 135, 84); // Green
        }

        return new MLAnalysisResult(percentageScore, probability, riskLevel, statusColor, fv.explanations, triggers, fv.isOfficialGovEdu);
    }
}

class MLAnalysisResult {
    final int scorePercent;
    final double rawProbability;
    final String riskLevel;
    final Color color;
    final List<String> featureNotes;
    final List<MatchedTrigger> triggers;
    final boolean isOfficialGov;

    public MLAnalysisResult(int scorePercent, double rawProbability, String riskLevel,
                            Color color, List<String> featureNotes, List<MatchedTrigger> triggers, boolean isOfficialGov) {
        this.scorePercent = scorePercent;
        this.rawProbability = rawProbability;
        this.riskLevel = riskLevel;
        this.color = color;
        this.featureNotes = featureNotes;
        this.triggers = triggers;
        this.isOfficialGov = isOfficialGov;
    }
}

// =========================================================================
// 5. PRESENTATION & OS LAYER: PhishShieldApp Desktop Window
// =========================================================================
public class PhishShieldApp extends JFrame {
    private final JTextArea inputArea = new JTextArea(6, 40);
    private final JLabel scoreLabel = new JLabel("ML Phishing Probability: 0% (Safe)", SwingConstants.CENTER);
    private final JProgressBar progressBar = new JProgressBar(0, 100);
    private final DefaultListModel<String> listModel = new DefaultListModel<>();
    private final PhishShieldMLAnalyzer analyzer = new PhishShieldMLAnalyzer();
    private boolean clipboardMonitorRunning = false;
    private Thread clipboardThread;

    public PhishShieldApp() {
        setTitle("PhishShield — Machine Learning Malicious Link Detection System (VTU 1BCP308)");
        setSize(780, 680);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);
        setLayout(new BorderLayout(10, 10));

        // Header Banner
        JPanel headerPanel = new JPanel(new GridLayout(2, 1));
        headerPanel.setBackground(new Color(16, 32, 58));
        headerPanel.setBorder(new EmptyBorder(14, 18, 14, 18));

        JLabel title = new JLabel("🛡️ PhishShield: Machine Learning Malicious Link Detection System");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        title.setForeground(Color.WHITE);

        JLabel subtitle = new JLabel("VTU 1BCP308 Review Prototype | 11-Feature Logistic Regression Model + Real-Time OS Daemon");
        subtitle.setFont(new Font("Segoe UI", Font.PLAIN, 12));
        subtitle.setForeground(new Color(14, 165, 233));

        headerPanel.add(title);
        headerPanel.add(subtitle);
        add(headerPanel, BorderLayout.NORTH);

        // Center Panel: Input Area & Controls
        JPanel centerPanel = new JPanel(new BorderLayout(8, 8));
        centerPanel.setBorder(new EmptyBorder(10, 16, 10, 16));

        JLabel inputPrompt = new JLabel("Paste suspicious URL, SMS, Email, or WhatsApp message to inspect with ML:");
        inputPrompt.setFont(new Font("Segoe UI", Font.BOLD, 12));
        centerPanel.add(inputPrompt, BorderLayout.NORTH);

        inputArea.setFont(new Font("Segoe UI", Font.PLAIN, 13));
        inputArea.setLineWrap(true);
        inputArea.setWrapStyleWord(true);
        centerPanel.add(new JScrollPane(inputArea), BorderLayout.CENTER);

        // Control Buttons
        JPanel btnPanel = new JPanel(new FlowLayout(FlowLayout.LEFT, 10, 5));
        JButton analyzeBtn = new JButton("🔍 Run ML Inference");
        analyzeBtn.setBackground(new Color(13, 110, 253));
        analyzeBtn.setForeground(Color.WHITE);
        analyzeBtn.setFocusPainted(false);

        JButton sampleScamBtn = new JButton("📋 Load Phishing Sample");
        JButton clearBtn = new JButton("Clear");
        JCheckBox clipboardBox = new JCheckBox("OS Clipboard Auto-Monitor (Daemon Thread)");
        clipboardBox.setFont(new Font("Segoe UI", Font.BOLD, 11));

        btnPanel.add(analyzeBtn);
        btnPanel.add(sampleScamBtn);
        btnPanel.add(clearBtn);
        btnPanel.add(clipboardBox);
        centerPanel.add(btnPanel, BorderLayout.SOUTH);

        add(centerPanel, BorderLayout.CENTER);

        // Bottom Panel: ML Threat Dashboard & Feature Decomposition
        JPanel bottomPanel = new JPanel(new BorderLayout(6, 6));
        bottomPanel.setBorder(new EmptyBorder(5, 16, 16, 16));

        JPanel resultHeader = new JPanel(new GridLayout(2, 1, 4, 4));
        scoreLabel.setFont(new Font("Segoe UI", Font.BOLD, 16));
        progressBar.setValue(0);
        progressBar.setStringPainted(true);
        progressBar.setPreferredSize(new Dimension(100, 26));

        resultHeader.add(scoreLabel);
        resultHeader.add(progressBar);
        bottomPanel.add(resultHeader, BorderLayout.NORTH);

        JList<String> findingsList = new JList<>(listModel);
        findingsList.setFont(new Font("Segoe UI", Font.PLAIN, 12));
        JScrollPane findingsScroll = new JScrollPane(findingsList);
        findingsScroll.setPreferredSize(new Dimension(100, 160));
        findingsScroll.setBorder(BorderFactory.createTitledBorder("Machine Learning Feature Vectors & Statistical Anomalies"));
        bottomPanel.add(findingsScroll, BorderLayout.CENTER);

        add(bottomPanel, BorderLayout.SOUTH);

        // Action Listeners
        analyzeBtn.addActionListener(e -> runAnalysis());
        clearBtn.addActionListener(e -> {
            inputArea.setText("");
            listModel.clear();
            scoreLabel.setText("ML Phishing Probability: 0% (Safe)");
            progressBar.setValue(0);
        });

        sampleScamBtn.addActionListener(e -> {
            inputArea.setText("URGENT: Your electricity connection will be disconnected tonight at 9:30 PM due to unpaid bill. " +
                    "Contact Cyber Crime Branch officer at 9811223344 or verify your KYC suspended status immediately via http://bit.ly/karnataka-power-bill-verify.xyz");
            runAnalysis();
        });

        clipboardBox.addActionListener(e -> {
            if (clipboardBox.isSelected()) {
                startClipboardMonitor();
            } else {
                stopClipboardMonitor();
            }
        });
    }

    private void runAnalysis() {
        String text = inputArea.getText().trim();
        if (text.isEmpty()) {
            JOptionPane.showMessageDialog(this, "Please enter or paste content to analyze.", "Input Empty", JOptionPane.WARNING_MESSAGE);
            return;
        }

        MLAnalysisResult result = analyzer.analyze(text);
        scoreLabel.setText(String.format("Logistic Regression Probability: %d%% — %s", result.scorePercent, result.riskLevel));
        scoreLabel.setForeground(result.color);
        progressBar.setValue(result.scorePercent);
        progressBar.setForeground(result.color);

        listModel.clear();
        listModel.addElement(String.format("📊 Logistic Regression Output: Logit z = %+.2f | P(Phishing | x) = %.4f (%d%%)",
                Math.log(result.rawProbability / (1.0 - Math.min(0.9999, Math.max(0.0001, result.rawProbability)))),
                result.rawProbability, result.scorePercent));

        if (result.isOfficialGov) {
            listModel.addElement("🏛️ AUTHENTICATED GOVERNMENT DOMAIN: Recognized .gov.in/.nic.in national registry (-9.50 bias applied).");
        }

        if (result.featureNotes.isEmpty() && result.triggers.isEmpty()) {
            listModel.addElement("✅ All extracted features are within normal benign thresholds. No anomalies detected.");
        } else {
            listModel.addElement("--- Detected Feature Vector Influences (x1 ... x11) ---");
            for (String note : result.featureNotes) {
                listModel.addElement("  ⚡ " + note);
            }
            if (!result.triggers.isEmpty()) {
                listModel.addElement("--- Semantic Scanned Trigger Phrases ---");
                for (MatchedTrigger mt : result.triggers) {
                    listModel.addElement("  🔍 Matched Scam Trigger: '" + mt.phrase + "' (weight=" + mt.weight + ")");
                }
            }
        }
    }

    private void startClipboardMonitor() {
        clipboardMonitorRunning = true;
        clipboardThread = new Thread(() -> {
            Clipboard clipboard = Toolkit.getDefaultToolkit().getSystemClipboard();
            String lastContent = "";
            while (clipboardMonitorRunning) {
                try {
                    Transferable contents = clipboard.getContents(null);
                    if (contents != null && contents.isDataFlavorSupported(DataFlavor.stringFlavor)) {
                        String current = (String) contents.getTransferData(DataFlavor.stringFlavor);
                        if (!current.equals(lastContent) && !current.trim().isEmpty()) {
                            lastContent = current;
                            SwingUtilities.invokeLater(() -> {
                                inputArea.setText(current);
                                runAnalysis();
                            });
                        }
                    }
                    Thread.sleep(1500);
                } catch (Exception ignored) {}
            }
        });
        clipboardThread.setDaemon(true);
        clipboardThread.start();
        JOptionPane.showMessageDialog(this,
                "OS Clipboard Auto-Monitor Active!\nAny link or text copied in Windows will be automatically evaluated by the Logistic Regression ML model.",
                "ML Daemon Active", JOptionPane.INFORMATION_MESSAGE);
    }

    private void stopClipboardMonitor() {
        clipboardMonitorRunning = false;
        if (clipboardThread != null) clipboardThread.interrupt();
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            try {
                UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
            } catch (Exception ignored) {}
            new PhishShieldApp().setVisible(true);
        });
    }
}
