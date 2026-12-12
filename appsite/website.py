"""This website: what the host sees, who is responsible, your rights (GDPR Art. 13).

**Shared rather than owned**, like the Impressum and the security notice: every
site is the same static files on the same host, run by the same operator, so
what a visit discloses is the same for every app and is written once here.
`legal.page` appends it to every `privacy.html`; an app's own privacy text
says what *the app* does and never repeats this.

Data only, so `legal` can import it and `check_text.py --texts appsite` reads
it like an app's text table. Placeholders: `{github}` (GitHub's privacy
statement), `{controller}` (name, address and mail from the Impressum block),
`{authority}` (the supervisory authority, `authority`/`authority_url` in the
same block). Formal register: it is a privacy policy.

English approved by the owner, 12 Dec 2026 (after the business session's
review of all nine sites: no legal basis for the host's logs anywhere, no
controller or rights on five of them).
"""

#: The fragment a link reaches the section by.
ANCHOR = "website"

TEXT = {
"en": {"h": "This website",
       "p_static": "These pages are static files served by GitHub Pages. They set no cookies, embed no scripts, load nothing from other sites and run no analytics.",
       "p_logs": "When you open a page, GitHub, Inc. (USA), which hosts this site for us, receives your IP address, the page requested, the time and your browser’s identification, and may keep them in its server logs to deliver and secure the service; see {github}. The legal basis is our legitimate interest in publishing this site securely and reliably (Art. 6(1)(f) GDPR). GitHub is certified under the EU–US Data Privacy Framework, which covers the transfer to the United States. We have no access to these logs and do not combine them with anything else.",
       "p_rights": "Responsible for this website is {controller}. You have the right to access, rectification, erasure and restriction of processing, to data portability, and to object to processing based on legitimate interest (Art. 15–18, 20 and 21 GDPR). You can also complain to a data-protection supervisory authority, in particular the one where you live or work, or ours: {authority}.",
       "github": "GitHub’s privacy statement"},
"de": {"h": "Diese Website",
       "p_static": "Diese Seiten sind statische Dateien, die über GitHub Pages ausgeliefert werden. Sie setzen keine Cookies, binden keine Skripte ein, laden nichts von anderen Websites und verwenden keine Analysedienste.",
       "p_logs": "Wenn Sie eine Seite aufrufen, erhält GitHub, Inc. (USA), das diese Website für uns hostet, Ihre IP-Adresse, die aufgerufene Seite, den Zeitpunkt und die Kennung Ihres Browsers und kann diese Daten in seinen Server-Logs speichern, um den Dienst bereitzustellen und abzusichern; siehe {github}. Rechtsgrundlage ist unser berechtigtes Interesse, diese Website sicher und zuverlässig zu veröffentlichen (Art. 6 Abs. 1 lit. f DSGVO). GitHub ist nach dem EU-US Data Privacy Framework zertifiziert, das die Übermittlung in die Vereinigten Staaten abdeckt. Wir haben keinen Zugriff auf diese Logs und führen sie mit keinen anderen Daten zusammen.",
       "p_rights": "Verantwortlich für diese Website ist {controller}. Sie haben das Recht auf Auskunft, Berichtigung, Löschung und Einschränkung der Verarbeitung, auf Datenübertragbarkeit sowie das Recht, einer auf berechtigtem Interesse beruhenden Verarbeitung zu widersprechen (Art. 15–18, 20 und 21 DSGVO). Sie können sich außerdem bei einer Datenschutz-Aufsichtsbehörde beschweren, insbesondere bei der an Ihrem Wohnort oder Arbeitsplatz, oder bei der für uns zuständigen: {authority}.",
       "github": "Datenschutzerklärung von GitHub"},
"fr": {"h": "Ce site web",
       "p_static": "Ces pages sont des fichiers statiques servis par GitHub Pages. Elles ne déposent aucun cookie, n’intègrent aucun script, ne chargent rien depuis d’autres sites et n’utilisent aucun outil de mesure d’audience.",
       "p_logs": "Lorsque vous ouvrez une page, GitHub, Inc. (États-Unis), qui héberge ce site pour nous, reçoit votre adresse IP, la page demandée, l’heure et l’identification de votre navigateur, et peut les conserver dans ses journaux de serveur afin de fournir et de sécuriser le service ; voir {github}. La base juridique est notre intérêt légitime à publier ce site de manière sûre et fiable (art. 6, paragraphe 1, point f), du RGPD). GitHub est certifié au titre du cadre de protection des données UE–États-Unis (Data Privacy Framework), qui couvre le transfert vers les États-Unis. Nous n’avons pas accès à ces journaux et ne les combinons avec aucune autre donnée.",
       "p_rights": "Le responsable du traitement pour ce site web est {controller}. Vous disposez d’un droit d’accès, de rectification, d’effacement et de limitation du traitement, d’un droit à la portabilité des données et d’un droit d’opposition au traitement fondé sur l’intérêt légitime (art. 15 à 18, 20 et 21 du RGPD). Vous pouvez également introduire une réclamation auprès d’une autorité de contrôle de la protection des données, en particulier celle de votre lieu de résidence ou de travail, ou auprès de la nôtre : {authority}.",
       "github": "la déclaration de confidentialité de GitHub"},
"es": {"h": "Este sitio web",
       "p_static": "Estas páginas son archivos estáticos servidos por GitHub Pages. No instalan cookies, no incrustan scripts, no cargan nada de otros sitios y no utilizan herramientas de analítica.",
       "p_logs": "Cuando usted abre una página, GitHub, Inc. (EE. UU.), que aloja este sitio por cuenta nuestra, recibe su dirección IP, la página solicitada, la hora y la identificación de su navegador, y puede conservarlas en sus registros de servidor para prestar el servicio y protegerlo; consulte {github}. La base jurídica es nuestro interés legítimo en publicar este sitio de forma segura y fiable (art. 6, apartado 1, letra f), del RGPD). GitHub está certificado en el Marco de Privacidad de Datos UE-EE. UU. (Data Privacy Framework), que ampara la transferencia a Estados Unidos. No tenemos acceso a estos registros ni los combinamos con ningún otro dato.",
       "p_rights": "El responsable de este sitio web es {controller}. Usted tiene derecho de acceso, rectificación, supresión y limitación del tratamiento, a la portabilidad de los datos y a oponerse al tratamiento basado en el interés legítimo (arts. 15 a 18, 20 y 21 del RGPD). También puede presentar una reclamación ante una autoridad de control de protección de datos, en particular la del lugar donde reside o trabaja, o ante la nuestra: {authority}.",
       "github": "la declaración de privacidad de GitHub"},
"it": {"h": "Questo sito web",
       "p_static": "Queste pagine sono file statici serviti da GitHub Pages. Non impostano cookie, non incorporano script, non caricano nulla da altri siti e non usano strumenti di analisi.",
       "p_logs": "Quando apre una pagina, GitHub, Inc. (USA), che ospita questo sito per nostro conto, riceve il Suo indirizzo IP, la pagina richiesta, l’ora e l’identificativo del Suo browser, e può conservarli nei propri log del server per erogare e proteggere il servizio; si veda {github}. La base giuridica è il nostro legittimo interesse a pubblicare questo sito in modo sicuro e affidabile (art. 6, paragrafo 1, lettera f), del GDPR). GitHub è certificata nell’ambito del Quadro UE-USA per la protezione dei dati personali (Data Privacy Framework), che copre il trasferimento verso gli Stati Uniti. Non abbiamo accesso a questi log e non li combiniamo con nessun altro dato.",
       "p_rights": "Il titolare del trattamento per questo sito web è {controller}. Lei ha il diritto di accesso, di rettifica, di cancellazione e di limitazione del trattamento, il diritto alla portabilità dei dati e il diritto di opporsi al trattamento basato sul legittimo interesse (artt. 15–18, 20 e 21 del GDPR). Può inoltre proporre reclamo a un’autorità di controllo per la protezione dei dati, in particolare quella del luogo in cui risiede o lavora, oppure alla nostra: {authority}.",
       "github": "l’informativa sulla privacy di GitHub"},
"pt": {"h": "Este site",
       "p_static": "Estas páginas são arquivos estáticos servidos pelo GitHub Pages. Elas não definem cookies, não incorporam scripts, não carregam nada de outros sites e não usam ferramentas de análise.",
       "p_logs": "Quando você abre uma página, a GitHub, Inc. (EUA), que hospeda este site para nós, recebe o seu endereço IP, a página solicitada, o horário e a identificação do seu navegador, e pode mantê-los nos registros de seus servidores para prestar e proteger o serviço; consulte {github}. A base legal é o nosso legítimo interesse em publicar este site de forma segura e confiável (art. 6.º, n.º 1, alínea f), do RGPD da União Europeia). A GitHub é certificada no Quadro de Privacidade de Dados UE-EUA (Data Privacy Framework), que abrange a transferência para os Estados Unidos. Não temos acesso a esses registros e não os combinamos com nenhum outro dado.",
       "p_rights": "O responsável por este site é {controller}. Você tem direito de acesso, retificação, apagamento e limitação do tratamento, à portabilidade dos dados e de se opor ao tratamento baseado no legítimo interesse (arts. 15 a 18, 20 e 21 do RGPD). Você também pode apresentar uma reclamação a uma autoridade de controle de proteção de dados, em especial a do local onde mora ou trabalha, ou à nossa: {authority}.",
       "github": "a declaração de privacidade da GitHub"},
"ru": {"h": "Этот сайт",
       "p_static": "Эти страницы — статические файлы, которые раздаёт GitHub Pages. Они не устанавливают cookie, не встраивают скрипты, ничего не загружают с других сайтов и не используют аналитику.",
       "p_logs": "Когда вы открываете страницу, компания GitHub, Inc. (США), которая размещает этот сайт по нашему поручению, получает ваш IP-адрес, запрошенную страницу, время и идентификатор вашего браузера и может хранить эти данные в журналах своих серверов, чтобы предоставлять сервис и обеспечивать его безопасность; см. {github}. Правовое основание — наш законный интерес в том, чтобы публиковать этот сайт безопасно и надёжно (ст. 6(1)(f) GDPR). GitHub сертифицирована по программе EU–US Data Privacy Framework, которая охватывает передачу данных в США. У нас нет доступа к этим журналам, и мы не объединяем их ни с какими другими данными.",
       "p_rights": "За этот сайт отвечает {controller}. Вы имеете право на доступ к данным, их исправление, удаление и ограничение обработки, на переносимость данных, а также право возразить против обработки, основанной на законном интересе (ст. 15–18, 20 и 21 GDPR). Вы также можете подать жалобу в надзорный орган по защите данных, в частности по месту вашего жительства или работы, или в наш: {authority}.",
       "github": "политику конфиденциальности GitHub"},
"uk": {"h": "Цей сайт",
       "p_static": "Ці сторінки — статичні файли, які роздає GitHub Pages. Вони не встановлюють cookie, не вбудовують скриптів, нічого не завантажують з інших сайтів і не використовують аналітику.",
       "p_logs": "Коли ви відкриваєте сторінку, компанія GitHub, Inc. (США), яка розміщує цей сайт за нашим дорученням, отримує вашу IP-адресу, запитану сторінку, час і ідентифікатор вашого браузера та може зберігати ці дані в журналах своїх серверів, щоб надавати сервіс і забезпечувати його безпеку; див. {github}. Правова підстава — наш законний інтерес у тому, щоб публікувати цей сайт безпечно й надійно (ст. 6(1)(f) GDPR). GitHub сертифікована за програмою EU–US Data Privacy Framework, яка охоплює передачу даних до США. Ми не маємо доступу до цих журналів і не поєднуємо їх з жодними іншими даними.",
       "p_rights": "За цей сайт відповідає {controller}. Ви маєте право на доступ до даних, їх виправлення, видалення та обмеження обробки, на перенесення даних, а також право заперечити проти обробки, що ґрунтується на законному інтересі (ст. 15–18, 20 і 21 GDPR). Ви також можете подати скаргу до наглядового органу із захисту даних, зокрема за місцем вашого проживання чи роботи, або до нашого: {authority}.",
       "github": "політику конфіденційності GitHub"},
"el": {"h": "Αυτός ο ιστότοπος",
       "p_static": "Αυτές οι σελίδες είναι στατικά αρχεία που παρέχονται μέσω του GitHub Pages. Δεν ορίζουν cookies, δεν ενσωματώνουν σενάρια (scripts), δεν φορτώνουν τίποτα από άλλους ιστότοπους και δεν χρησιμοποιούν εργαλεία ανάλυσης επισκεψιμότητας.",
       "p_logs": "Όταν ανοίγετε μια σελίδα, η GitHub, Inc. (ΗΠΑ), η οποία φιλοξενεί αυτόν τον ιστότοπο για λογαριασμό μας, λαμβάνει τη διεύθυνση IP σας, τη σελίδα που ζητήθηκε, την ώρα και το αναγνωριστικό του προγράμματος περιήγησής σας, και μπορεί να τα διατηρεί στα αρχεία καταγραφής των διακομιστών της για να παρέχει και να προστατεύει την υπηρεσία· βλ. {github}. Νομική βάση είναι το έννομο συμφέρον μας να δημοσιεύουμε αυτόν τον ιστότοπο με ασφάλεια και αξιοπιστία (άρθρο 6 παρ. 1 στοιχ. στ΄ ΓΚΠΔ). Η GitHub είναι πιστοποιημένη στο Πλαίσιο Προστασίας Δεδομένων ΕΕ-ΗΠΑ (Data Privacy Framework), το οποίο καλύπτει τη διαβίβαση προς τις Ηνωμένες Πολιτείες. Δεν έχουμε πρόσβαση σε αυτά τα αρχεία καταγραφής και δεν τα συνδυάζουμε με κανένα άλλο στοιχείο.",
       "p_rights": "Υπεύθυνος επεξεργασίας για αυτόν τον ιστότοπο: {controller}. Έχετε δικαίωμα πρόσβασης, διόρθωσης, διαγραφής και περιορισμού της επεξεργασίας, δικαίωμα στη φορητότητα των δεδομένων και δικαίωμα εναντίωσης στην επεξεργασία που βασίζεται σε έννομο συμφέρον (άρθρα 15–18, 20 και 21 ΓΚΠΔ). Μπορείτε επίσης να υποβάλετε καταγγελία σε εποπτική αρχή προστασίας δεδομένων, ιδίως σε εκείνη του τόπου όπου κατοικείτε ή εργάζεστε, ή στη δική μας: {authority}.",
       "github": "τη δήλωση απορρήτου της GitHub"},
"ja": {"h": "このウェブサイトについて",
       "p_static": "これらのページは GitHub Pages から配信される静的ファイルです。Cookie を設定せず、スクリプトを埋め込まず、他のサイトから何も読み込まず、アクセス解析も行いません。",
       "p_logs": "お客様がページを開くと、当サイトを当方のためにホスティングしている GitHub, Inc.（米国）が、お客様の IP アドレス、要求されたページ、日時およびブラウザの識別情報を受け取り、サービスの提供と安全確保のためにサーバーログに保存することがあります。詳しくは{github}をご覧ください。法的根拠は、当サイトを安全かつ確実に公開するという当方の正当な利益です（GDPR 第6条第1項(f)）。GitHub は EU-米国データプライバシーフレームワーク（Data Privacy Framework）の認証を受けており、米国への移転は同フレームワークの対象となっています。当方はこれらのログにアクセスできず、他のいかなるデータとも組み合わせません。",
       "p_rights": "当ウェブサイトの管理者（データ管理者）は、{controller}です。お客様には、アクセス、訂正、消去、処理の制限を求める権利、データポータビリティの権利、正当な利益に基づく処理に異議を述べる権利があります（GDPR 第15条～第18条、第20条および第21条）。また、データ保護監督機関、特にお客様の居住地または勤務地の監督機関、または当方の監督機関に苦情を申し立てることができます：{authority}。",
       "github": "GitHub のプライバシーに関する声明"},
"ko": {"h": "이 웹사이트",
       "p_static": "이 페이지들은 GitHub Pages가 제공하는 정적 파일입니다. 쿠키를 설정하지 않고, 스크립트를 포함하지 않으며, 다른 사이트에서 아무것도 불러오지 않고, 분석 도구도 사용하지 않습니다.",
       "p_logs": "페이지를 열면 이 사이트를 저희를 위해 호스팅하는 GitHub, Inc.(미국)가 귀하의 IP 주소, 요청한 페이지, 시각 및 브라우저 식별 정보를 받으며, 서비스 제공과 보안을 위해 이를 서버 로그에 보관할 수 있습니다. 자세한 내용은 {github}을 참조하십시오. 법적 근거는 이 사이트를 안전하고 안정적으로 게시하려는 저희의 정당한 이익입니다(GDPR 제6조 제1항 (f)). GitHub은 EU-미국 데이터 프라이버시 프레임워크(Data Privacy Framework) 인증을 받았으며, 미국으로의 이전은 이 프레임워크의 적용을 받습니다. 저희는 이 로그에 접근할 수 없으며 다른 어떤 데이터와도 결합하지 않습니다.",
       "p_rights": "이 웹사이트의 책임자(개인정보 처리 책임자)는 {controller}입니다. 귀하는 열람, 정정, 삭제 및 처리 제한을 요구할 권리, 개인정보 이동권, 정당한 이익에 근거한 처리에 반대할 권리를 가집니다(GDPR 제15조~제18조, 제20조 및 제21조). 또한 개인정보 보호 감독기관, 특히 귀하가 거주하거나 일하는 곳의 감독기관 또는 저희의 감독기관에 민원을 제기할 수 있습니다: {authority}.",
       "github": "GitHub 개인정보 처리방침"},
}
