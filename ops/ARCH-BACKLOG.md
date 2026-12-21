# Architecture series backlog (Astra study, 21/12/2026)

Programme for the series "Inside the AWS contact center", written by Astra. Episodes 3 to 36 already exist in `scripts/` (090-123) and cover many of these subjects with other titles: before writing a new episode, list the titles of existing scripts of the series and take the next subject below that no existing script covers. Episode numbers below are Astra's, not the series' real numbers (continue the numbering of the latest script). Every mechanism keeps its AWS documentation link; figures stay simulated. AWS facts to respect: the product is also called "Amazon Connect Customer" in recent docs (keep "Amazon Connect" in voice and titles); Voice ID reached end of support on 20 May 2026 (never present it as a feature to deploy); show Amazon Data Firehose (or a consumer) when records reach S3; KMS manages keys, it does not receive files; Contact Lens redaction can miss data.

# 3. Programme complet des 60 épisodes

## Arc 1 — The route from bot to human

**Jours 1 à 3 · Épisodes 3 à 8**

Objectif éditorial — partir du parcours déjà présenté et montrer comment un appel atteint réellement un conseiller.

| Ép. | Titre et accroche de 2 s | Flux documenté et services AWS | Condition et panne illustrée | Correctif et élément sauvegardable |
|---|---|---|---|---|
| 3 | **Why the bot won't let you leave** — “Human, please!” | Caller → Amazon Connect → Amazon Lex → Connect → Queue → Agent. [Get customer input](https://docs.aws.amazon.com/connect/latest/adminguide/get-customer-input.html) | L'intention de transfert ou le chemin de repli renvoie au bot. | Prévoir une sortie explicite et limiter les répétitions. **Human handoff checklist.** |
| 4 | **What happens when nobody presses a key?** — “Still waiting?” | Caller → Connect → Get customer input → Timeout / Default → Help. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/get-customer-input.html) | Absence de réponse et touche inconnue suivent la même boucle. | Tester séparément silence, mauvaise touche et choix valide. **IVR input test card.** |
| 5 | **Why the office is open on a holiday** — “We're closed!” | Connect → Check hours → Open / Closed → Queue / Message. [Hours](https://docs.aws.amazon.com/connect/latest/adminguide/check-hours-of-operation.html) · [Overrides](https://docs.aws.amazon.com/connect/latest/adminguide/hours-of-operation-overrides.html) | Le calendrier choisi ne contient pas l'exception attendue. | Vérifier le calendrier, le fuseau et la date. **Before / during / after test.** |
| 6 | **The queue you selected never got the call** — “Wrong team.” | Connect → Set working queue → Transfer to queue → Billing. [Working queue](https://docs.aws.amazon.com/connect/latest/adminguide/set-working-queue.html) · [Transfer](https://docs.aws.amazon.com/connect/latest/adminguide/transfer-to-queue.html) | Une autre branche modifie la destination avant le transfert. | Vérifier la dernière sélection et la destination réelle. **Intent-to-queue matrix.** |
| 7 | **Where calls go when a queue is full** — “Queue full.” | Connect → Transfer to queue → At capacity / Error → Alternative. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/transfer-to-queue.html) | Pour un contact entrant, la branche de capacité conduit à une impasse. | Distinguer saturation et erreur technique. **Queue overflow decision tree.** |
| 8 | **Agents are online. Why is nobody answering?** — “Online. Waiting.” | Queue → Routing profile → Eligible agent. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/routing-profiles.html) | La file ou le canal vocal manque dans le profil, ou les conseillers ne sont pas disponibles. | Vérifier file, canal, disponibilité et concurrence. **Agent eligibility checklist.** |

**Motif animé dominant** — un paquet arrive au centre de l'écran, plusieurs destinations s'allument, une seule reçoit le contact.

---

## Arc 2 — Callbacks and Lambda behind the scenes

**Jours 4 à 6 · Épisodes 9 à 14**

Objectif éditorial — expliquer les dépendances qui transforment un simple menu vocal en application distribuée.

| Ép. | Titre et accroche de 2 s | Flux documenté et services AWS | Condition et panne illustrée | Correctif et élément sauvegardable |
|---|---|---|---|---|
| 9 | **A valid number that Connect cannot call** — “Valid. Blocked.” | Caller → Connect → Set callback number → Success / Invalid / Not dialable. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/set-callback-number.html) | Le numéro est valide mais sa destination n'est pas autorisée pour l'instance. | Tester les trois résultats. **Callback number test matrix.** |
| 10 | **Why a callback rings again** — “Again?” | Connect → Callback queue → Agent → Customer → Retry. [Queued callbacks](https://docs.aws.amazon.com/connect/latest/adminguide/setup-queued-cb.html) · [Retry settings](https://docs.aws.amazon.com/connect/latest/adminguide/transfer-to-queue.html) | Dans le scénario agent-first, les nouvelles tentatives sont mal comprises ou trop nombreuses. | Distinguer tentative initiale, répétitions et répondeur. **Retry calculation.** |
| 11 | **When Lambda makes a caller wait** — “Still loading.” | Connect → AWS Lambda → Lookup → Connect → Fallback. [Lambda block](https://docs.aws.amazon.com/connect/latest/adminguide/invoke-lambda-function-block.html) | Un appel synchrone dépasse le délai ou échoue. | Définir un budget et tester le chemin de secours. **Dependency timeout card.** |
| 12 | **Why the first Lambda answer disappeared** — “Data vanished.” | Lambda A → Connect → Set contact attributes → Lambda B → Routing. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/connect-lambda-functions.html) | La référence externe pointe vers la réponse la plus récente. | Conserver immédiatement les valeurs nécessaires. **Attribute ownership map.** |
| 13 | **The right answer in the wrong format** — “Invalid response.” | Lambda → STRING_MAP / JSON → Connect → Decision. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/invoke-lambda-function-block.html) | La forme de la réponse diffère du mode de validation configuré. | Tester le contrat de réponse et les champs absents. **Response contract checklist.** |
| 14 | **Can the call continue while Lambda works?** — “Don't wait.” | Connect → Lambda asynchronous → Other flow blocks → Load result. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/invoke-lambda-function-block.html) | Le flux tente d'utiliser le résultat avant sa disponibilité ou perd son identifiant. | Conserver l'identifiant d'invocation et définir la stratégie d'attente. **Sync versus async decision card.** |

**Motif animé dominant** — le chemin du client progresse pendant qu'un second flux de données effectue un aller-retour.

---

## Arc 3 — Bots, knowledge and generative AI

**Jours 7 à 9 · Épisodes 15 à 20**

Objectif éditorial — rendre intelligible le fonctionnement d'un bot et de l'assistance générative, avec leurs conditions de fonctionnement.

| Ép. | Titre et accroche de 2 s | Flux documenté et services AWS | Condition et panne illustrée | Correctif et élément sauvegardable |
|---|---|---|---|---|
| 15 | **Which version of your bot is answering?** — “Old bot?” | Connect → Amazon Lex V2 alias → Bot version. [AWS](https://docs.aws.amazon.com/lexv2/latest/dg/versions-aliases.html) | L'alias utilisé en production pointe vers une ancienne version. | Vérifier alias, version et test vocal. **Bot release record.** |
| 16 | **What Lex does when it doesn't understand** — “Say that again.” | Caller → Lex → AMAZON.FallbackIntent → Help / Lambda. [AWS](https://docs.aws.amazon.com/lexv2/latest/dg/built-in-intent-fallback.html) | Les réponses non reconnues entraînent une répétition excessive. | Compter les échecs et prévoir une sortie. **Fallback escalation rule.** |
| 17 | **The Lambda hidden inside your bot** — “Another Lambda?” | Connect → Lex → Lambda code hook → Lex → Connect. [AWS](https://docs.aws.amazon.com/lexv2/latest/dg/lambda-attach-console.html) | La fonction attendue n'est pas associée au bon alias ou à la bonne langue. | Vérifier alias, langue et activation du hook. **Bot dependency map.** |
| 18 | **How an agent gets a live suggestion** — “Help arrived.” | Customer → Connect → Contact Lens real-time → Connect AI agents → Agent. [Assistant block](https://docs.aws.amazon.com/connect/latest/adminguide/connect-assistant-block.html) · [AI agents](https://docs.aws.amazon.com/connect/latest/adminguide/connect-ai-agent.html) | Les analyses temps réel ou l'association à l'assistant sont absentes. | Tester la chaîne complète avec une question connue. **Agent assist readiness check.** |
| 19 | **Where an AI answer gets its facts** — “Source?” | Agent app → Amazon Bedrock Knowledge Bases → Retrieval → Model → Answer and citations. [AWS](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-how-retrieval.html) | Une architecture personnalisée retrouve un document obsolète ou peu pertinent. | Contrôler la source et rejouer des questions de référence. **Answer evaluation sheet.** |
| 20 | **What a Bedrock guardrail actually checks** — “Blocked.” | App → Bedrock Guardrails → Model → Output check → Agent. [Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-use-independent-api.html) · [Knowledge Bases](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-test-retrieve-generate.html) | Une équipe suppose que tous les documents récupérés sont automatiquement inspectés. | Cartographier les points de contrôle et tester les refus. **Input / retrieval / output matrix.** |

Les épisodes 19 et 20 décrivent une architecture applicative possible. Il faut éviter de les présenter comme l'implémentation interne systématique de toutes les fonctions d'Amazon Connect.

---

## Arc 4 — Audio, transcription and Contact Lens

**Jours 10 à 12 · Épisodes 21 à 26**

Objectif éditorial — prolonger l'épisode 2 avec des incidents isolés et des représentations plus précises des flux média.

| Ép. | Titre et accroche de 2 s | Flux documenté et services AWS | Condition et panne illustrée | Correctif et élément sauvegardable |
|---|---|---|---|---|
| 21 | **Why half the conversation is missing** — “Only one voice.” | Caller ↔ Connect ↔ Agent → Recording → S3. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/set-up-recordings.html) | La configuration d'enregistrement sélectionne un seul participant. | Vérifier les participants et écouter un appel de test. **Recording scope checklist.** |
| 22 | **The second audio path inside a call** — “Live copy.” | Connect → Start media streaming → Kinesis Video Streams → Consumer. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/enable-live-media-streams.html) | La diffusion est activée au niveau de l'instance mais le flux ne la démarre pas. | Vérifier activation, démarrage et arrêt. **Streaming lifecycle map.** |
| 23 | **Can you separate the two voices?** — “Which speaker?” | Customer audio / Audio heard by customer → Kinesis Video Streams → Application. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/plan-live-media-streams.html) | Le consommateur interprète mal les pistes. | Identifier chaque piste avec une phrase de contrôle. **Audio track test.** |
| 24 | **Why a live transcript changes its mind** — “That word changed.” | Application → Amazon Transcribe → Partial result → Final result. [AWS](https://docs.aws.amazon.com/transcribe/latest/dg/streaming-partial-results.html) | L'application déclenche une action à partir d'une transcription intermédiaire. | Distinguer résultats provisoires et finalisés. **Transcript state rule.** |
| 25 | **Why analytics disappear after a transfer** — “Transcript ends.” | Contact A → Transfer → Contact B → Contact Lens. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/enable-analytics.html) | Un transfert crée un nouveau contact dont l'analyse n'est pas activée. La documentation prévoit une exception pour certains transferts de file à file. | Tester chaque type de transfert. **Analytics continuity matrix.** |
| 26 | **Did redaction catch everything?** — “Still visible.” | Recording → Contact Lens → Redacted output → Reviewer. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/sensitive-data-redaction.html) | Une information synthétique sensible subsiste dans le résultat. | Examiner des échantillons et limiter les accès aux originaux. **Redaction validation checklist.** |

**Motif animé dominant** — deux flux audio de sens opposé, suivis d'une séparation entre enregistrement, diffusion et analyse.

---

## Arc 5 — Contact records, streaming and the data lake

**Jours 13 à 15 · Épisodes 27 à 32**

Objectif éditorial — montrer pourquoi des tableaux de bord construits sur les mêmes appels peuvent donner des résultats différents.

| Ép. | Titre et accroche de 2 s | Flux documenté et services AWS | Condition et panne illustrée | Correctif et élément sauvegardable |
|---|---|---|---|---|
| 27 | **One call, several contact records** — “One or three?” | Contact A → Transfer → Contact B → Contact records. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/ctr-data-model.html) | Le reporting assimile chaque segment à un nouveau parcours client. | Définir le niveau de comptage et examiner les identifiants liés. **Call-versus-contact rule.** |
| 28 | **Why yesterday's calls appeared twice** — “Double counted.” | Connect → Kinesis Data Streams → Consumer → Reporting database. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/ctr-data-model.html) | Une nouvelle livraison du même contact est ajoutée comme une ligne indépendante. | Dédupliquer avec ContactId et comparer LastUpdateTimestamp. **Deduplication rule.** |
| 29 | **How contact records reach S3** — “Where's the file?” | Connect → Amazon Data Firehose → Amazon S3. [Connect](https://docs.aws.amazon.com/connect/latest/adminguide/data-streaming.html) · [Firehose](https://docs.aws.amazon.com/firehose/latest/dev/create-configure-backup.html) | Le consommateur attend un fichier immédiat alors que la livraison utilise une mise en mémoire tampon. | Mesurer le délai réel et vérifier la destination. **Delivery timeline.** |
| 30 | **When one bad event slows down a batch** — “Batch failed.” | Kinesis Data Streams → AWS Lambda → Destination. [AWS](https://docs.aws.amazon.com/lambda/latest/dg/services-kinesis-batchfailurereporting.html) | Le traitement échoue sur un enregistrement et rejoue des données avec une stratégie mal configurée. | Configurer les réponses partielles lorsque cela convient et rendre le traitement idempotent. **Batch recovery card.** |
| 31 | **Where agent status changes go** — “Available when?” | Agent → Connect → Agent event stream → Kinesis → Dashboard. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/agent-event-streams.html) · [Modèle](https://docs.aws.amazon.com/connect/latest/adminguide/agent-event-stream-model.html) | Les heures d'événement et de réception sont confondues. | Conserver les horodatages et identifier la source de chaque état. **Agent event timeline.** |
| 32 | **How to query the contact center data lake** — “No rows?” | Connect analytics data lake → AWS RAM → Lake Formation → Amazon Athena. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/datalake-tables.html) | Partage, autorisations ou lien de ressource incomplets. | Valider le partage et une requête de référence. **Data lake access checklist.** |

Pour cet arc, je recommande d'utiliser deux paquets graphiquement distincts portant le même identifiant fictif afin de rendre la déduplication immédiatement compréhensible.

---

## Arc 6 — CRM, Customer Profiles, Cases and Tasks

**Jours 16 à 18 · Épisodes 33 à 38**

Objectif éditorial — montrer le parcours de l'information depuis le système métier jusqu'au bureau du conseiller.

| Ép. | Titre et accroche de 2 s | Flux documenté et services AWS | Condition et panne illustrée | Correctif et élément sauvegardable |
|---|---|---|---|---|
| 33 | **How customer data reaches the agent** — “Who is calling?” | CRM → Customer Profiles integration → Unified profile → Agent. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/integrate-external-apps-customer-profiles.html) | La donnée attendue n'est pas importée ou actualisée comme prévu. | Vérifier le connecteur, la donnée source et sa fraîcheur. **CRM freshness checklist.** |
| 34 | **Why two customers became one profile** — “Wrong identity.” | CRM object → Customer Profiles mapping → Profile. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/customer-profiles-object-type-mapping.html) | Un rapprochement mal conçu utilise une donnée partagée. | Tester les cas de collision avec des données synthétiques. **Matching key review.** |
| 35 | **What happens when one number finds two people** — “Two matches.” | Caller → Connect → Get profile → Success / Multiple / None. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/customer-profiles-block.html) | Une branche de recherche multiple divulgue ou sélectionne le mauvais profil. | Prévoir une vérification complémentaire. **Profile lookup decision tree.** |
| 36 | **Why a case doesn't open for the agent** — “Missing case.” | Customer Profiles → Connect Cases → Link contact → Agent workspace. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/cases-block.html) | Le lien entre le contact et le dossier n'est pas configuré comme prévu. | Vérifier recherche, liaison et affichage. **Case visibility test.** |
| 37 | **How a phone call becomes a task** — “Call ended. Work didn't.” | Connect flow → Create task → Task flow → Queue → Agent. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/create-task-block.html) | La tâche est créée mais suit une file ou un canal sans conseiller éligible. | Contrôler modèle, flux et routage des tâches. **Task delivery checklist.** |
| 38 | **Why an outbound campaign skips someone** — “Skipped.” | Customer Profiles segment → Outbound campaigns → Communication limits → Recipient. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/guided-campaign-builder.html) | Une limite de communication configurée exclut le destinataire. | Contrôler l'éligibilité et les règles de sollicitation. **Campaign eligibility matrix.** |

Les séquences CRM utiliseront uniquement des identifiants fictifs. L'identification d'un profil et l'authentification d'une personne doivent apparaître comme deux opérations distinctes.

---

## Arc 7 — Security, permissions and encryption

**Jours 19 à 21 · Épisodes 39 à 44**

Objectif éditorial — rendre visibles les décisions d'accès et les dépendances de sécurité.

| Ép. | Titre et accroche de 2 s | Flux documenté et services AWS | Condition et panne illustrée | Correctif et élément sauvegardable |
|---|---|---|---|---|
| 39 | **Who can change your contact center?** — “Access denied.” | Administrator → AWS IAM → Amazon Connect API → Resource. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/security_iam_service-with-iam.html) | Une action ou une ressource n'est pas couverte par l'autorisation attendue. | Vérifier identité, action et ressource. **IAM permission matrix.** |
| 40 | **Why an agent can sign in but cannot work** — “Signed in. Stuck.” | User → Connect security profile → Workspace → Feature. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/connect-security-profiles.html) | Le profil fonctionnel ne donne pas les permissions requises. | Tester les parcours correspondant à chaque rôle. **Role-based acceptance checklist.** |
| 41 | **Who can listen to a recorded call?** — “Who heard it?” | Supervisor → Contact search → Recording permission → Playback. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/assign-permissions-to-review-recordings.html) | La consultation du contact et celle de l'enregistrement sont confondues. | Tester séparément recherche, lecture et accès aux variantes. **Recording access matrix.** |
| 42 | **Why an encrypted recording won't open** — “File exists.” | Authorized application → S3 object ↔ AWS KMS → Playback. [AWS](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) | Une application accède à l'objet S3 mais ne dispose pas des droits nécessaires sur la clé. | Contrôler séparément accès à l'objet et déchiffrement. **S3 / KMS access card.** |
| 43 | **What your contact flow writes into logs** — “Visible in logs.” | Connect flow → Set logging behavior → CloudWatch Logs. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/contact-flow-log-data.html) | Des données de test sensibles apparaissent dans le détail d'un bloc journalisé. | Encadrer la journalisation et inspecter les résultats. **Sensitive logging map.** |
| 44 | **What happens after Voice ID ends?** — “Service retired.” | Historical flow → Retired Voice ID dependency → Approved replacement process. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/amazonconnect-voiceid-end-of-support.html) | Une ancienne procédure suppose encore le fonctionnement du service retiré. | Inventorier les dépendances et tester un processus d'authentification approuvé. **Retirement migration checklist.** |

La solution de remplacement de l'épisode 44 reste volontairement générique. Il n'existe pas de substitut universel que l'on puisse recommander sans connaître les exigences d'identité du centre de contact.

---

## Arc 8 — Multi-region resilience and capacity

**Jours 22 à 24 · Épisodes 45 à 50**

Objectif éditorial — montrer qu'une architecture résiliente implique les numéros, les agents, les dépendances et les quotas.

| Ép. | Titre et accroche de 2 s | Flux documenté et services AWS | Condition et panne illustrée | Correctif et élément sauvegardable |
|---|---|---|---|---|
| 45 | **Can your contact center survive a regional outage?** — “Region unavailable.” | Amazon Connect instance A ↔ Global Resiliency replica B → Traffic distribution group. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/setup-connect-global-resiliency.html) | La région ou la configuration n'est pas éligible, ou la réplication n'est pas prête. | Vérifier les prérequis et la paire de régions. **Regional readiness map.** |
| 46 | **A backup region without a working phone number** — “Nobody can call.” | Phone number → Traffic distribution group → Flow A / Flow B. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/claim-phone-numbers-traffic-distribution-groups.html) | Le numéro n'est pas relié au bon flux dans l'une des régions. | Tester les associations dans les deux régions. **Number-to-flow inventory.** |
| 47 | **Calls moved. The agents didn't.** — “Empty region.” | Traffic distribution → Region B → Agent distribution and sign-in. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/update-telephony-traffic-distribution.html) | La téléphonie est déplacée sans capacité humaine correspondante. | Coordonner trafic, agents et connexion. **Failover sequence.** |
| 48 | **The Lambda missing from the backup region** — “Replica incomplete.” | Regional Connect flow → Regional Lambda / Lex → Application. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/connect-global-resiliency-requirements.html) | Une dépendance externe n'est pas disponible dans la région de secours. | Vérifier fonctions, références, bots et droits régionaux. **Dependency parity matrix.** |
| 49 | **Your backup region has a smaller ceiling** — “Quota reached.” | Calls → Replica instance → Service quotas → Routing. [Requirements](https://docs.aws.amazon.com/connect/latest/adminguide/connect-global-resiliency-requirements.html) · [Quotas](https://docs.aws.amazon.com/connect/latest/adminguide/amazon-connect-service-limits.html) | Les quotas de l'instance de secours sont insuffisants pour le trafic prévu. | Comparer les quotas effectivement accordés. **Capacity parity sheet.** |
| 50 | **What happens to callbacks during failover?** — “Still waiting.” | Queued customer-first callback → ChannelsConfig → Linked Region. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/update-telephony-traffic-distribution.html) | Une bascule de téléphonie seule ne couvre pas les rappels en attente. | Vérifier le groupe par défaut, le mode de rappel et la configuration des canaux. **Callback failover test.** |

**Point de vigilance majeur.** Ces animations ne doivent promettre ni une continuité automatique de toutes les conversations en cours ni une absence d'interruption. Le déplacement de nouvelles communications, le comportement des rappels et le sort des sessions existantes sont des questions distinctes.

---

## Arc 9 — Observability and incident detection

**Jours 25 à 27 · Épisodes 51 à 56**

Objectif éditorial — montrer les signaux réellement disponibles lorsqu'un appel rencontre un problème.

| Ép. | Titre et accroche de 2 s | Flux documenté et services AWS | Condition et panne illustrée | Correctif et élément sauvegardable |
|---|---|---|---|---|
| 51 | **The difference between a flow error and a fatal error** — “Which error?” | Connect → ContactFlowErrors / ContactFlowFatalErrors → CloudWatch. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/monitoring-cloudwatch.html) | L'exploitation additionne des indicateurs de nature différente. | Séparer branche d'erreur exécutée et échec système. **Metric interpretation card.** |
| 52 | **The number that points nowhere** — “No flow.” | Phone number → Missing flow association → MisconfiguredPhoneNumbers → CloudWatch. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/monitoring-cloudwatch.html) | Un numéro a perdu son association de flux. | Comparer inventaire des numéros, associations et appels de recette. **Phone number validation checklist.** |
| 53 | **How close are you to the call limit?** — “Almost full.” | Connect → ConcurrentCallsPercentage / CallsBreachingConcurrencyQuota → CloudWatch alarm. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/monitoring-cloudwatch.html) | L'équipe surveille les dépassements sans signal préventif adapté. | Associer suivi d'utilisation et compteur de dépassements. **Capacity alarm pair.** |
| 54 | **The alarm that stays quiet when data disappears** — “No data.” | Metric → CloudWatch alarm → Missing-data policy → Alarm action. [AWS](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html) | Le comportement choisi pour les points absents masque une interruption. | Tester le comportement avec et sans données. **Missing-data decision table.** |
| 55 | **Where real-time contact events go** — “Event missing.” | Connect → Amazon EventBridge → Rule → Consumer. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/contact-events.html) | Le consommateur suppose que le flux best effort constitue un registre exhaustif. | Prévoir une réconciliation avec une autre source adaptée. **Event reconciliation rule.** |
| 56 | **What happens when an event cannot be delivered?** — “Delivery failed.” | EventBridge → Target failure → Amazon SQS dead-letter queue → Operator. [AWS](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-rule-dlq.html) | Une cible indisponible ne dispose pas d'un traitement des échecs exploitable. | Configurer les droits, la file de rejet et sa surveillance. **Failed-event recovery checklist.** |

L'épisode 56 doit préciser qu'une file de rejet traite les échecs de livraison à une cible. Elle ne récupère pas un événement qui n'a jamais été émis par le service source.

---

## Arc 10 — Deployment, rollback and cloud costs

**Jours 28 à 30 · Épisodes 57 à 62**

Objectif éditorial — relier conception, changements, exploitation et impact financier.

| Ép. | Titre et accroche de 2 s | Flux documenté et services AWS | Condition et panne illustrée | Correctif et élément sauvegardable |
|---|---|---|---|---|
| 57 | **Why a copied flow breaks in production** — “Worked in test.” | Source flow → JSON export → Target Connect instance → Resource resolution. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/contact-flow-import-export.html) | Une file ou une dépendance n'a pas été résolue comme prévu. | Examiner les références résolues et non résolues. **Environment mapping sheet.** |
| 58 | **Can you deploy a contact flow as code?** — “Flow as code.” | Git → AWS CloudFormation → AWS::Connect::ContactFlow → Instance. [AWS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-contactflow.html) | Le modèle contient des références propres à un autre environnement. | Paramétrer les ressources et tester le résultat. **Infrastructure-as-code checklist.** |
| 59 | **Who approves a contact center change?** — “Ready to ship?” | Source → AWS CodePipeline → Tests → Manual approval → Deployment. [AWS](https://docs.aws.amazon.com/codepipeline/latest/userguide/approvals-action-add.html) | L'approbation ne présente aucune preuve de recette. | Fournir version, différences, tests et retour arrière. **Release approval card.** |
| 60 | **How to get yesterday's flow back** — “Roll it back.” | Published version → Previous version → Publish → Test call. [AWS](https://docs.aws.amazon.com/connect/latest/adminguide/flow-version-control.html) | Une ancienne version est consultée ou sauvegardée sans être remise en service. | Vérifier publication, dépendances et appel réel. **Rollback procedure.** |
| 61 | **What one extra minute really costs** — “Another minute.” | Call duration → Connect voice usage + Telephony → Cost model. [Tarification AWS](https://aws.amazon.com/products/connect/customer/pricing/) | Une estimation mélange les composantes tarifaires ou ignore les conditions du contrat. | Séparer durée, usage de service et téléphonie. **Volume × duration × applicable rate.** |
| 62 | **Why a dashboard scans too much data** — “One huge query.” | Amazon S3 → Partitioned table → Amazon Athena → Dashboard. [AWS](https://docs.aws.amazon.com/athena/latest/ug/partitions.html) | Une requête lit des périodes inutiles dans un modèle de données partitionné. | Filtrer sur la partition et comparer les volumes lus. **Query cost review card.** |

Le dernier épisode ouvre naturellement un deuxième cycle consacré aux architectures de reporting, à la qualité des données et aux coûts d'exploitation.

---


# Animation patterns

# 5. Recommandations d'animation

## 5.1 Les huit motifs à privilégier

Ces recommandations sont des choix créatifs. Leur potentiel de diffusion doit être confirmé avec les statistiques du compte.

### Motif A — La distribution

```text
                    Billing queue → Agent A
                   ↗
Caller → Connect ──→ Sales queue  → Agent B
                   ↘
                    Help queue   → Agent C
```

**Mise en scène**

Un flux central reçoit plusieurs appels. Les paquets prennent successivement des chemins différents. La file concernée par l'explication reste lumineuse.

**Usage idéal** — routage, profils, compétences, files, langues.

**Valeur éditoriale** — très élevée. Le spectateur comprend la fonction du centre de contact avant même d'entendre le commentaire.

### Motif B — La bifurcation entre réussite et erreur

```text
                         → Success → Billing
Caller → Connect → Lambda
                         → Error   → Help
```

**Mise en scène**

Montrer d'abord le chemin normal. Rejouer exactement le même trajet jusqu'à la panne. La carte devient orange. Une troisième séquence montre le chemin de secours en vert.

**Usage idéal** — Lambda, Lex, CRM, disponibilité des ressources.

**Valeur éditoriale** — très élevée. Cette composition fournit une histoire complète en quelques secondes.

### Motif C — La file d'attente qui grossit

```text
Incoming calls    Queue          Agents

 ● ● ● ● ●    →  ● ● ● ●   →    A
 ● ● ● ● ●    →  ● ● ● ●   →    B
                  ● ● ● ●
```

**Mise en scène**

Le nombre de paquets entrants dépasse temporairement le nombre de sorties. Une jauge et un compteur simulé matérialisent l'accumulation.

**Usage idéal** — saturation, callbacks, quotas, indisponibilité, changements de capacité.

**Valeur éditoriale** — très élevée. Le problème est immédiatement perceptible par une audience métier.

### Motif D — Le fan-out

```text
                    → Recording → S3
                   ↗
Caller → Connect ──→ Analytics → Contact Lens
                   ↘
                    → Events → EventBridge
```

**Mise en scène**

Le chemin principal reste visible. Des branches apparaissent progressivement autour de celui-ci.

**Usage idéal** — audio, événements, enregistrements, reporting.

**Précaution technique** — identifier les données transportées par chaque branche. Un événement de contact, un fichier audio et un résultat analytique représentent des objets différents.

### Motif E — L'aller-retour avec une dépendance

```text
Connect ── request ──→ Lambda ── lookup ──→ Database
Connect ←─ response ── Lambda ←─ result ─── Database
```

**Mise en scène**

Le paquet aller est cyan. La réponse est bleue ou verte. Un petit indicateur de temps apparaît pendant l'attente.

**Usage idéal** — CRM, Lambda, base de données, bot, authentification.

**Valeur éditoriale** — élevée. Le spectateur voit que l'application dépend d'une réponse extérieure.

### Motif F — La panne qui se propage

```text
Database unavailable
         ↓
Lambda cannot complete lookup
         ↓
Routing decision unavailable
         ↓
Customer receives fallback
```

**Mise en scène**

La première carte touchée devient orange. Les conséquences apparaissent successivement avec un style différent.

**Usage idéal** — recherche de cause racine, surveillance, dépendances.

**Précaution** — distinguer la ressource réellement défaillante des composants qui subissent ses effets.

### Motif G — La bascule régionale

```text
                 Region A
              Connect → Agents
             ↗
Phone number
             ↘
              Connect → Agents
                 Region B
```

**Mise en scène**

Deux zones équilibrées à gauche et à droite. Les flux sont redirigés progressivement. Les agents et les dépendances changent d'état séparément.

**Usage idéal** — Global Resiliency, quotas, disponibilité des fonctions régionales.

**Valeur éditoriale** — très élevée pour une audience d'architectes.

### Motif H — Le doublon invisible

```text
Contact A → Event A ──→ Reporting
          → Event A ──→ Reporting
                         ↓
                    Deduplicate
```

**Mise en scène**

Deux paquets portent le même identifiant visuel. Le compteur monte deux fois. Une règle de déduplication corrige le résultat.

**Usage idéal** — Kinesis, contact records, événements, traitement des lots.

---

## 5.2 Évolutions recommandées du moteur `arch`

Le moteur existant offre déjà les briques essentielles. L'examen du code permet de proposer les évolutions suivantes, classées par valeur éditoriale.

| Priorité | Évolution | Valeur | Effort estimé |
|---|---|---|---|
| P0 | Flèches directionnelles persistantes | Très élevée | Faible |
| P0 | Démarrage séquentiel des flux | Très élevée | Moyen |
| P0 | Arrêt progressif des paquets sur panne | Très élevée | Faible à moyen |
| P0 | Étiquette sémantique du flux | Très élevée | Faible |
| P0 | Compteur et accumulation de file | Très élevée | Moyen |
| P1 | Aller et retour sur chemins séparés | Élevée | Moyen |
| P1 | Apparition d'un chemin de secours après panne | Élevée | Moyen |
| P1 | Groupes visuels Région A / Région B | Élevée | Moyen |
| P1 | Chronomètre simulé attaché à une carte | Élevée | Faible |
| P1 | Identifiant stable sur un paquet | Élevée | Moyen |
| P2 | Différenciation graphique audio, données, commandes | Élevée | Moyen |
| P2 | Traces historiques atténuées | Moyenne | Moyen |
| P2 | Transitions de caméra entre vue globale et détail | Moyenne | Élevé |
| P2 | Mode avant/après sur deux architectures | Moyenne | Élevé |
| P3 | Import automatique d'un diagramme d'infrastructure | Limitée pour les Shorts | Élevé |

