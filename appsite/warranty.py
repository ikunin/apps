"""Warranty and liability: the clause in the EU-safe form, for an app that has
nothing of its own to add to it.

A bare "provided as is / no warranty" is void for EU consumers (§ 305c,
§§ 327 ff., § 309 No. 7 BGB), and a clause that falls takes the whole clause
with it. This one keeps the statutory rights, limits only what may be limited,
and names no app's particular risks — so it is true for any of them.

**Not imposed**: unlike `website.py` it is not appended by `legal.page`. An
app whose terms name its own risks (an AI's output, a video encoder) keeps its
own clause; an app with nothing to add renders `legal.warranty(language)` in
place of one. The template does.

Data only; formal register. English approved by the owner, 12 Dec 2026.
"""

TEXT = {
"en": {"h": "Warranty and liability",
       "p_rights": "Your statutory rights, including the legal guarantee for digital products, are not affected. Beyond them, the app is provided as it is and as available, and we do not promise that it runs without interruption or error.",
       "p_liability": "We are liable without limit for intent and gross negligence, for injury to life, body or health, under product liability law, and wherever else the law does not allow a limit. For slight negligence we are liable only for breach of an obligation essential to the contract, and then only for the typical, foreseeable damage; otherwise liability for slight negligence is excluded. This applies equally to anyone acting for us."},
"de": {"h": "Gewährleistung und Haftung",
       "p_rights": "Ihre gesetzlichen Rechte, einschließlich der gesetzlichen Gewährleistung für digitale Produkte, bleiben unberührt. Darüber hinaus wird die App so bereitgestellt, wie sie ist und wie sie verfügbar ist, und wir sichern nicht zu, dass sie ohne Unterbrechung oder Fehler läuft.",
       "p_liability": "Wir haften unbeschränkt für Vorsatz und grobe Fahrlässigkeit, für Schäden aus der Verletzung des Lebens, des Körpers oder der Gesundheit, nach dem Produkthaftungsrecht und überall sonst, wo das Gesetz keine Beschränkung zulässt. Bei leichter Fahrlässigkeit haften wir nur für die Verletzung einer wesentlichen Vertragspflicht und dann nur für den vertragstypischen, vorhersehbaren Schaden; im Übrigen ist die Haftung für leichte Fahrlässigkeit ausgeschlossen. Dies gilt ebenso für alle, die für uns handeln."},
"fr": {"h": "Garantie et responsabilité",
       "p_rights": "Vos droits légaux, y compris la garantie légale de conformité des contenus et services numériques, ne sont pas affectés. Au-delà, l’app est fournie telle quelle et selon sa disponibilité, et nous ne garantissons pas qu’elle fonctionne sans interruption ni erreur.",
       "p_liability": "Notre responsabilité est illimitée en cas de faute intentionnelle ou de faute lourde, d’atteinte à la vie, à l’intégrité physique ou à la santé, au titre de la responsabilité du fait des produits défectueux et dans tous les autres cas où la loi n’autorise aucune limitation. En cas de négligence légère, nous ne sommes responsables que de la violation d’une obligation essentielle du contrat, et seulement à hauteur du dommage typique et prévisible ; pour le reste, toute responsabilité pour négligence légère est exclue. Il en va de même pour toute personne agissant pour notre compte."},
"es": {"h": "Garantía y responsabilidad",
       "p_rights": "Sus derechos legales, incluida la garantía legal de los contenidos y servicios digitales, no se ven afectados. Más allá de ellos, la app se ofrece tal cual y según disponibilidad, y no garantizamos que funcione sin interrupciones ni errores.",
       "p_liability": "Respondemos sin límite en caso de dolo y negligencia grave, de daños a la vida, la integridad física o la salud, conforme a la normativa de responsabilidad por productos defectuosos y en cualquier otro caso en que la ley no permita una limitación. En caso de negligencia leve, solo respondemos del incumplimiento de una obligación esencial del contrato y, en ese caso, únicamente del daño típico y previsible; en lo demás, queda excluida la responsabilidad por negligencia leve. Lo mismo se aplica a cualquier persona que actúe por cuenta nuestra."},
"it": {"h": "Garanzia e responsabilità",
       "p_rights": "I Suoi diritti di legge, compresa la garanzia legale per i contenuti e servizi digitali, restano impregiudicati. Al di là di essi, l’app è fornita così com’è e secondo disponibilità, e non garantiamo che funzioni senza interruzioni o errori.",
       "p_liability": "Rispondiamo senza limiti per dolo e colpa grave, per danni alla vita, all’integrità fisica o alla salute, ai sensi della normativa sulla responsabilità per danno da prodotti difettosi e in ogni altro caso in cui la legge non consenta limitazioni. Per colpa lieve rispondiamo solo della violazione di un obbligo essenziale del contratto, e in tal caso solo del danno tipico e prevedibile; per il resto, la responsabilità per colpa lieve è esclusa. Lo stesso vale per chiunque agisca per nostro conto."},
"pt": {"h": "Garantia e responsabilidade",
       "p_rights": "Os seus direitos legais, incluindo a garantia legal para produtos digitais, não são afetados. Além deles, o app é fornecido no estado em que se encontra e conforme a disponibilidade, e não garantimos que funcione sem interrupções ou erros.",
       "p_liability": "Respondemos sem limite por dolo e culpa grave, por danos à vida, à integridade física ou à saúde, nos termos da legislação de responsabilidade pelo produto e em qualquer outro caso em que a lei não permita limitação. Em caso de culpa leve, respondemos apenas pela violação de uma obrigação essencial do contrato e, nesse caso, somente pelo dano típico e previsível; nos demais casos, a responsabilidade por culpa leve fica excluída. O mesmo se aplica a qualquer pessoa que atue em nosso nome."},
"ru": {"h": "Гарантия и ответственность",
       "p_rights": "Ваши права, предусмотренные законом, в том числе установленная законом гарантия на цифровые продукты, не затрагиваются. Сверх этого приложение предоставляется «как есть» и «по мере доступности», и мы не обещаем, что оно будет работать без перебоев и ошибок.",
       "p_liability": "Мы несём неограниченную ответственность за умысел и грубую неосторожность, за вред жизни, телу или здоровью, по законодательству об ответственности за продукцию и во всех иных случаях, когда закон не допускает ограничения. При лёгкой неосторожности мы отвечаем только за нарушение существенного договорного обязательства и лишь в размере типичного, предвидимого ущерба; в остальном ответственность за лёгкую неосторожность исключена. То же относится ко всем, кто действует от нашего имени."},
"uk": {"h": "Гарантія та відповідальність",
       "p_rights": "Ваші права, передбачені законом, зокрема встановлена законом гарантія на цифрові продукти, не зачіпаються. Понад це застосунок надається «як є» і «в міру доступності», і ми не обіцяємо, що він працюватиме без перебоїв і помилок.",
       "p_liability": "Ми несемо необмежену відповідальність за умисел і грубу необережність, за шкоду життю, тілу чи здоров’ю, за законодавством про відповідальність за продукцію та в усіх інших випадках, коли закон не допускає обмеження. За легкої необережності ми відповідаємо лише за порушення істотного договірного зобов’язання і лише в розмірі типової, передбачуваної шкоди; в іншому відповідальність за легку необережність виключена. Те саме стосується всіх, хто діє від нашого імені."},
"el": {"h": "Εγγύηση και ευθύνη",
       "p_rights": "Τα εκ του νόμου δικαιώματά σας, συμπεριλαμβανομένης της νόμιμης εγγύησης για ψηφιακά προϊόντα, δεν θίγονται. Πέρα από αυτά, η εφαρμογή παρέχεται ως έχει και όπως είναι διαθέσιμη, και δεν υποσχόμαστε ότι θα λειτουργεί χωρίς διακοπές ή σφάλματα.",
       "p_liability": "Ευθυνόμαστε απεριόριστα για δόλο και βαριά αμέλεια, για βλάβη της ζωής, του σώματος ή της υγείας, σύμφωνα με τη νομοθεσία για την ευθύνη λόγω ελαττωματικών προϊόντων και σε κάθε άλλη περίπτωση όπου ο νόμος δεν επιτρέπει περιορισμό. Σε περίπτωση ελαφράς αμέλειας ευθυνόμαστε μόνο για παράβαση ουσιώδους συμβατικής υποχρέωσης και μόνο για την τυπική, προβλέψιμη ζημία· κατά τα λοιπά, η ευθύνη για ελαφρά αμέλεια αποκλείεται. Το ίδιο ισχύει για οποιονδήποτε ενεργεί για λογαριασμό μας."},
"ja": {"h": "保証および責任",
       "p_rights": "デジタル製品に関する法定保証を含め、お客様の法律上の権利は影響を受けません。それを超える部分について、アプリは現状のまま、かつ提供可能な範囲で提供され、中断やエラーなく動作することは約束いたしません。",
       "p_liability": "当方は、故意および重過失、生命・身体・健康の侵害、製造物責任法に基づく責任、その他法律が制限を認めないすべての場合について、無制限に責任を負います。軽過失の場合、当方は契約上の本質的な義務に違反したときに限り、かつ典型的で予見可能な損害の範囲でのみ責任を負い、それ以外の軽過失による責任は負いません。当方のために行動するすべての者についても同様です。"},
"ko": {"h": "보증 및 책임",
       "p_rights": "디지털 제품에 대한 법정 보증을 포함하여 귀하의 법적 권리는 영향을 받지 않습니다. 그 밖에는 앱이 현재 상태 그대로, 제공 가능한 범위에서 제공되며, 중단이나 오류 없이 작동한다고 약속하지 않습니다.",
       "p_liability": "저희는 고의 및 중과실, 생명·신체·건강의 침해, 제조물 책임법에 따른 책임, 그 밖에 법률이 제한을 허용하지 않는 모든 경우에 대해 무제한으로 책임을 집니다. 경과실의 경우 저희는 계약상 본질적인 의무를 위반한 경우에만, 그리고 전형적이고 예견 가능한 손해에 한해서만 책임을 지며, 그 밖의 경과실 책임은 배제됩니다. 이는 저희를 위해 행동하는 모든 사람에게도 동일하게 적용됩니다."},
}
