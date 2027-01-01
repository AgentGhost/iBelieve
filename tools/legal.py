"""Generate bilingual legal notice (Impressum) and privacy policy (Datenschutz) pages."""
from ui import ENGLISH, GERMAN, IMPRINT, IMPRINT_EN, PRIVACY, PRIVACY_EN, icon, page

EMAIL = "michaelnormann@live.de"
ADDRESS_DE = "Michael J. Normann<br>Wildberg 14<br>88138 Weißensberg<br>Deutschland"
ADDRESS_EN = "Michael J. Normann<br>Wildberg 14<br>88138 Weißensberg<br>Germany"


def _shell(title, body, en, alt_urls):
    home = ENGLISH if en else GERMAN
    back = "Back to the confession" if en else "Zum Bekenntnis"
    content = f"""<main class="wrap comparison legal" id="inhalt" tabindex="-1">
      <a class="action" href="{home}">{icon('left')}{back}</a>
      <h1>{title}</h1>
      {body}
    </main>"""
    return page(title, content, "legal", en, alt_urls=alt_urls)


def imprint_page(en=False):
    alt_urls = (IMPRINT, IMPRINT_EN)
    if en:
        body = f"""<p class="stats">Information pursuant to § 5 DDG (German Digital Services Act)</p>
      <section>
        <h2>Responsible person</h2>
        <p>{ADDRESS_EN}</p>
        <p>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      </section>
      <section>
        <h2>Responsible for content (§ 18 (2) MStV)</h2>
        <p>{ADDRESS_EN}</p>
      </section>
      <section>
        <h2>Nature of this website</h2>
        <p>This is a private, non-commercial website documenting personal convictions of faith.</p>
      </section>
      <section>
        <h2>Copyright and Bible texts</h2>
        <p>The texts of the confession are authored by Michael J. Normann. No Bible texts are stored directly inside the published HTML pages; verse previews are loaded live via <a href="https://www.biblegateway.com/share/tooltips/">Bible Gateway</a>.</p>
        <ul>
          <li>German: Schlachter 2000 (SLT), © 2000 Genfer Bibelgesellschaft · <a href="https://www.biblegateway.com/versions/Schlachter-2000-SCH2000/">Bible Gateway</a></li>
          <li>English: New King James Version® (NKJV®), © 1982 Thomas Nelson · <a href="https://www.biblegateway.com/versions/New-King-James-Version-NKJV-Bible/">Bible Gateway</a></li>
        </ul>
      </section>
      <section>
        <h2>External links</h2>
        <p>This website contains links to external third-party websites over whose content we have no control. Therefore, no liability is assumed for external content. The respective provider or operator is always responsible for the content of linked pages.</p>
      </section>"""
        return _shell("Imprint", body, True, alt_urls)

    body = f"""<p class="stats">Angaben gemäß § 5 DDG</p>
      <section>
        <h2>Verantwortlich</h2>
        <p>{ADDRESS_DE}</p>
        <p>E-Mail: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      </section>
      <section>
        <h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2>
        <p>{ADDRESS_DE}</p>
      </section>
      <section>
        <h2>Art des Angebots</h2>
        <p>Dies ist eine private, nichtkommerzielle Website zur Darstellung persönlicher Glaubensüberzeugungen.</p>
      </section>
      <section>
        <h2>Urheberrecht und Bibeltexte</h2>
        <p>Die eigenen Texte dieses Bekenntnisses stammen von Michael J. Normann. In den veröffentlichten HTML-Seiten sind keine Bibelvolltexte eingebettet; Versvorschauen werden live über <a href="https://www.biblegateway.com/share/tooltips/">Bible Gateway</a> geladen.</p>
        <ul>
          <li>Deutsch: Schlachter 2000 (SLT), © 2000 Genfer Bibelgesellschaft · <a href="https://www.biblegateway.com/versions/Schlachter-2000-SCH2000/">Bible Gateway</a></li>
          <li>Englisch: New King James Version® (NKJV®), © 1982 Thomas Nelson · <a href="https://www.biblegateway.com/versions/New-King-James-Version-NKJV-Bible/">Bible Gateway</a></li>
        </ul>
      </section>
      <section>
        <h2>Haftung für externe Links</h2>
        <p>Diese Website enthält Links zu externen Webseiten Dritter, auf deren Inhalte kein Einfluss besteht. Für diese fremden Inhalte wird keine Gewähr übernommen; verantwortlich ist stets der jeweilige Anbieter oder Betreiber der verlinkten Seiten.</p>
      </section>"""
    return _shell("Impressum", body, False, alt_urls)


def privacy_page(en=False):
    alt_urls = (PRIVACY, PRIVACY_EN)
    if en:
        body = f"""<p class="stats">Last updated: January 1, 2027</p>
      <section>
        <h2>1. Controller</h2>
        <p>{ADDRESS_EN}<br>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      </section>
      <section>
        <h2>2. Hosting (GitHub Pages)</h2>
        <p>This website is hosted on <strong>GitHub Pages</strong> (GitHub, Inc., 88 Colin P Kelly Jr St, San Francisco, CA 94107, USA / GitHub B.V., Prins Bernhardplein 200, 1097 JB Amsterdam, Netherlands). When you visit a page, technical connection data (such as IP address, date and time of access, requested URL, referrer, and browser type) may be processed in server logs to deliver the site securely and reliably (Art. 6 (1) (f) GDPR).</p>
        <p>Data may be transferred to the United States in accordance with GitHub's data protection safeguards. Details can be found in the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub General Privacy Statement</a>.</p>
      </section>
      <section>
        <h2>3. Live Bible verse previews (Bible Gateway)</h2>
        <p>To display Scripture passages without storing copyrighted full texts locally, your browser requests individual verse previews directly from <code>www.biblegateway.com</code> (HarperCollins Christian Publishing, Inc., USA). In doing so, your IP address and technical request data (e.g. requested verse reference and browser metadata) are transmitted to Bible Gateway (Art. 6 (1) (f) GDPR — legitimate interest in displaying referenced Scripture passages accurately and in line with licensing).</p>
        <p>When <em>“Inline verses”</em> is enabled (the default on touch devices), previews for visible sections load as you scroll. When it is disabled, previews are only requested when you hover over, focus, or tap a Scripture reference. See the <a href="https://www.biblegateway.com/legal/privacy/">Bible Gateway Privacy Policy</a> for further information.</p>
      </section>
      <section>
        <h2>4. Cookies, tracking, and local storage</h2>
        <p>This website does not use cookies, analytics, or advertising trackers. It only stores optional reading preferences locally in your browser via <code>localStorage</code>:</p>
        <ul>
          <li><code>glaubensgrundlagen.theme</code> (light/dark appearance)</li>
          <li><code>glaubensgrundlagen.size</code> (text size)</li>
          <li><code>glaubensgrundlagen.verse-popup</code> (inline verses vs. hover preview)</li>
          <li><code>glaubensgrundlagen.psalm-order</code> (systematic vs. Psalm order)</li>
        </ul>
        <p>These values never leave your device and can be cleared at any time in your browser settings.</p>
      </section>
      <section>
        <h2>5. Contact by email</h2>
        <p>If you contact us by email, your email address and the content of your message are processed solely to handle your inquiry (Art. 6 (1) (b) / (f) GDPR) and are not shared with third parties.</p>
      </section>
      <section>
        <h2>6. Your rights</h2>
        <p>Under the GDPR, you have the right to request access to, rectification, erasure, or restriction of processing of your personal data, to object to processing, and to lodge a complaint with a competent supervisory authority (e.g. the Bavarian State Office for Data Protection Supervision, BayLDA).</p>
      </section>"""
        return _shell("Privacy Policy", body, True, alt_urls)

    body = f"""<p class="stats">Stand: 1. Januar 2027</p>
      <section>
        <h2>1. Verantwortlicher</h2>
        <p>{ADDRESS_DE}<br>E-Mail: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      </section>
      <section>
        <h2>2. Hosting (GitHub Pages)</h2>
        <p>Diese Website wird über <strong>GitHub Pages</strong> bereitgestellt (GitHub, Inc., 88 Colin P Kelly Jr St, San Francisco, CA 94107, USA / GitHub B.V., Prins Bernhardplein 200, 1097 JB Amsterdam, Niederlande). Beim Aufruf der Seiten können technische Verbindungsdaten (z. B. IP-Adresse, Datum und Uhrzeit des Zugriffs, aufgerufene URL, Referrer und Browsertyp) zur sicheren und zuverlässigen Auslieferung verarbeitet werden (Art. 6 Abs. 1 lit. f DSGVO).</p>
        <p>Dabei kann eine Datenübermittlung in die USA auf Grundlage der Datenschutzgarantien von GitHub erfolgen. Weitere Informationen findest du in der <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement">Datenschutzerklärung von GitHub</a>.</p>
      </section>
      <section>
        <h2>3. Bibelvers-Vorschau (Bible Gateway)</h2>
        <p>Um Bibelstellen ohne lokale Speicherung urheberrechtlich geschützter Volltexte anzuzeigen, ruft dein Browser die einzelnen Versvorschauen direkt von <code>www.biblegateway.com</code> (HarperCollins Christian Publishing, Inc., USA) ab. Dabei werden u. a. deine IP-Adresse sowie technische Anfragedaten (z. B. abgefragte Bibelstelle und Browserinformationen) an Bible Gateway übermittelt (Art. 6 Abs. 1 lit. f DSGVO – berechtigtes Interesse an einer schnellen, lizenzkonformen Darstellung der zitierten Bibelstellen).</p>
        <p>Bei aktiviertem Schalter <em>„Verse im Text“</em> (auf Touchgeräten voreingestellt) werden die sichtbaren Abschnitte bereits beim Scrollen nachgeladen, damit die Stellen direkt lesbar sind. Ist der Schalter deaktiviert, erfolgt der Abruf erst beim Überfahren mit der Maus, beim Fokussieren per Tastatur oder beim Antippen einer Bibelstelle. Weitere Hinweise findest du in der <a href="https://www.biblegateway.com/legal/privacy/">Datenschutzerklärung von Bible Gateway</a>.</p>
      </section>
      <section>
        <h2>4. Cookies, Tracking und lokale Speicherung</h2>
        <p>Diese Website verwendet keine Cookies, keine Analyse-Tools und kein Tracking. Ausschließlich für optionale Leseeinstellungen nutzt sie den lokalen Speicher deines Browsers (<code>localStorage</code>):</p>
        <ul>
          <li><code>glaubensgrundlagen.theme</code> (helles/dunkles Farbschema)</li>
          <li><code>glaubensgrundlagen.size</code> (Schriftgröße)</li>
          <li><code>glaubensgrundlagen.verse-popup</code> (Verse im Text vs. Vorschau)</li>
          <li><code>glaubensgrundlagen.psalm-order</code> (systematische Reihenfolge vs. Psalmfolge)</li>
        </ul>
        <p>Diese Angaben verlassen dein Gerät nicht und können jederzeit in den Browsereinstellungen gelöscht werden.</p>
      </section>
      <section>
        <h2>5. Kontaktaufnahme per E-Mail</h2>
        <p>Wenn du per E-Mail Kontakt aufnimmst, werden deine E-Mail-Adresse und der Inhalt deiner Nachricht ausschließlich zur Bearbeitung deiner Anfrage verarbeitet (Art. 6 Abs. 1 lit. b / f DSGVO) und nicht an Dritte weitergegeben.</p>
      </section>
      <section>
        <h2>6. Deine Rechte</h2>
        <p>Du hast nach der DSGVO das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung sowie auf Widerspruch gegen die Verarbeitung deiner personenbezogenen Daten. Zudem besteht ein Beschwerderecht bei einer zuständigen Datenschutz-Aufsichtsbehörde (für Bayern: Bayerisches Landesamt für Datenschutzaufsicht – BayLDA).</p>
      </section>"""
    return _shell("Datenschutz", body, False, alt_urls)
