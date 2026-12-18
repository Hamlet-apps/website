<!--
  Post Office's page. It is laid out like the building works: a sorting desk
  where you send one message and watch it land in four pigeonholes, each in
  that reader's language and on the channel they chose, then a phone where the
  Telegram bot answers commands.
-->
<script lang="ts">
	interface Props {
		/** True when shown inside a village map window instead of as its own page. */
		embedded?: boolean;
	}

	let { embedded = false }: Props = $props();

	type Lang = 'en' | 'uk' | 'fr';
	type Sender = 'staff' | 'th' | 'pv';

	interface Mail {
		id: string;
		sender: Sender;
		from: string;
		/** News can be turned off by the reader; app messages are about them. */
		news: boolean;
		label: string;
		/** The building whose app shows the notification. */
		app: string;
		text: Record<Lang, { title: string; body: string; button: string }>;
	}

	const mail: Mail[] = [
		{
			id: 'fair',
			sender: 'staff',
			from: 'Written by staff',
			news: true,
			label: 'Spring fair newsletter',
			app: 'Town Hall',
			text: {
				en: {
					title: 'Spring fair this Saturday',
					body: 'Doors open at 10:00. Bring a friend.',
					button: 'See the programme'
				},
				uk: {
					title: 'Весняний ярмарок цієї суботи',
					body: 'Двері відчиняються о 10:00. Приводьте друзів.',
					button: 'Переглянути програму'
				},
				fr: {
					title: 'Foire de printemps ce samedi',
					body: 'Ouverture des portes à 10 h. Venez avec un ami.',
					button: 'Voir le programme'
				}
			}
		},
		{
			id: 'shift',
			sender: 'th',
			from: 'Sent by Town Hall',
			news: false,
			label: 'Shift reminder',
			app: 'Town Hall',
			text: {
				en: {
					title: 'Your shift is tomorrow',
					body: 'Kitchen helper, 9:00 at the parish hall.',
					button: 'Open my shift'
				},
				uk: {
					title: 'Ваша зміна завтра',
					body: 'Помічник на кухні, 9:00 у парафіяльній залі.',
					button: 'Відкрити мою зміну'
				},
				fr: {
					title: 'Votre quart est demain',
					body: 'Aide en cuisine, 9 h à la salle paroissiale.',
					button: 'Ouvrir mon quart'
				}
			}
		},
		{
			id: 'closed',
			sender: 'pv',
			from: 'Sent by Pavilion',
			news: true,
			label: 'Closed on Monday',
			app: 'Pavilion',
			text: {
				en: {
					title: 'The café is closed on Monday',
					body: 'We are back on Tuesday at 8:00.',
					button: 'See our hours'
				},
				uk: {
					title: 'У понеділок кафе зачинене',
					body: 'Повертаємося у вівторок о 8:00.',
					button: 'Години роботи'
				},
				fr: {
					title: 'Le café est fermé lundi',
					body: 'Nous revenons mardi à 8 h.',
					button: 'Voir nos heures'
				}
			}
		}
	];

	const readers = [
		{ name: 'Olena', lang: 'uk', reads: 'Ukrainian', channel: 'telegram', by: 'Telegram' },
		{ name: 'Marc', lang: 'fr', reads: 'French', channel: 'email', by: 'Email' },
		{ name: 'Priya', lang: 'en', reads: 'English', channel: 'push', by: 'Notification' },
		{ name: 'Sam', lang: 'en', reads: 'English', channel: 'email', by: 'Email', newsOff: true }
	] as const;

	let chosen = $state('fair');
	let sentId = $state('fair');
	// Counts sends, so sending the same message again replays the delivery.
	let run = $state(0);

	const sent = $derived(mail.find((m) => m.id === sentId) ?? mail[0]);
	const tally = $derived.by(() => {
		const held = readers.filter((r) => 'newsOff' in r && sent.news).length;
		const got = readers.length - held;
		return held
			? `${got} delivered, ${held} held back. Sam turned news off, and Post Office keeps to that.`
			: `${got} delivered. Sam turned news off, but this one is about his own shift, so it still comes.`;
	});

	function send() {
		sentId = chosen;
		run += 1;
	}

	// The Telegram counter.
	interface Bubble {
		id: number;
		who: 'me' | 'bot';
		text: string;
		/** Which buildings answered, shown under the bot's bubble. */
		route?: string;
		buttons?: string[];
	}

	const commands = [
		{
			name: '/start',
			text: 'Welcome to Maple Grove. You are connected. Send /settings to choose what you get here.',
			route: 'Built in'
		},
		{
			name: '/shifts',
			text: 'Your next shift: Kitchen helper, Saturday 9:00, parish hall.',
			route: 'Post Office → Switchboard → Town Hall',
			buttons: ['I can’t make it', 'Thanks']
		},
		{
			name: '/hours',
			text: 'The café is open until 15:00 today.',
			route: 'Post Office → Switchboard → Pavilion'
		}
	];

	const answers: Record<string, string> = {
		'I can’t make it': 'No problem. I told the coordinator, and your spot is open again.',
		Thanks: 'See you Saturday.'
	};

	let nextId = 2;
	let chat = $state<Bubble[]>([
		{ id: 0, who: 'me', text: '/start' },
		{ id: 1, who: 'bot', text: commands[0].text, route: commands[0].route }
	]);
	let screen = $state<HTMLElement>();

	function say(...bubbles: Omit<Bubble, 'id'>[]) {
		// Buttons belong to the newest message only, like a conversation that moved on.
		chat = [
			...chat.map((b) => ({ ...b, buttons: undefined })),
			...bubbles.map((b) => ({ ...b, id: nextId++ }))
		].slice(-8);
		requestAnimationFrame(() => screen?.scrollTo({ top: screen.scrollHeight }));
	}

	function command(name: string) {
		const found = commands.find((c) => c.name === name);
		if (!found) return;
		say(
			{ who: 'me', text: name },
			{ who: 'bot', text: found.text, route: found.route, buttons: found.buttons }
		);
	}

	function press(label: string) {
		say(
			{ who: 'me', text: label },
			{ who: 'bot', text: answers[label], route: 'Post Office → Switchboard → Town Hall' }
		);
	}

	const kinds = [
		{
			tag: 'Campaigns',
			title: 'News you write',
			text: 'Build a newsletter from blocks, pick the lists, send it now or schedule it, then read the report: who got it, by language and by channel.'
		},
		{
			tag: 'App messages',
			title: 'Mail your buildings send',
			text: 'Receipts, reminders and password links. Each building brings a starting template; staff restyle it in the same editor, and Reset to default is always there.'
		},
		{
			tag: 'Telegram',
			title: 'A bot that answers',
			text: 'Connect a bot and people link their account with one tap. Your own slash commands start a Switchboard workflow or call a web address, and the reply lands in the chat.'
		},
		{
			tag: 'Notifications',
			title: 'Through the apps people already have',
			text: 'Post Office never talks to phones itself. It hands a notification to the building whose app is on the phone, and that building rings.'
		}
	];

	const screens = [
		{
			src: 'editor',
			title: 'The block editor',
			text: 'Drag blocks into place, switch language tabs, or flip to HTML when you need to.',
			alt: 'The campaign editor: a list of blocks on the left and an email preview being built on the right.'
		},
		{
			src: 'template',
			title: 'App templates',
			text: 'An order confirmation from Pavilion, restyled by staff. The orange tags are filled in when it sends.',
			alt: 'The editor for an order confirmation template, with orange placeholder tags for the order details.'
		},
		{
			src: 'commands',
			title: 'Telegram commands',
			text: 'Give the bot a command and choose what answers it: a workflow or a web address.',
			alt: 'The list of Telegram commands, each with what it does when someone sends it.'
		},
		{
			src: 'outbox',
			title: 'The outbox',
			text: 'Every message, one row per person and channel. Failures say why in plain words, with Try again.',
			alt: 'The outbox: a table of sent messages with the person, the channel and whether it arrived.'
		},
		{
			src: 'send',
			title: 'Audience and send',
			text: 'Pick lists and channels, see how many people that is, and send now or later.',
			alt: 'The send screen of a campaign: lists to pick, channels, and a count of the people it will reach.'
		},
		{
			src: 'prefs',
			title: 'The reader’s page',
			text: 'One page where a person chooses, list by list, what they get by email, Telegram or notification.',
			alt: 'A reader’s preferences page: each list with a checkbox for email, Telegram and notifications.'
		}
	];

	const manners = [
		{
			title: 'Consent first',
			text: 'Sign-up boxes are never ticked for anyone. People confirm by email, and the proof is kept.'
		},
		{
			title: 'An easy way out',
			text: 'Every reader has one page to turn a list or a channel off. Post Office keeps to it.'
		},
		{
			title: 'Their language',
			text: 'Write each language in its own tab. A reader gets theirs, or your first language when a tab is empty.'
		},
		{
			title: 'Dead addresses',
			text: 'Bounced mail is spotted and the address is set aside, so your sender keeps its good name.'
		},
		{
			title: 'Daily limits',
			text: 'Sending through an ordinary mailbox? Set its daily limit and the rest waits for tomorrow.'
		},
		{
			title: 'Who does what',
			text: 'Owners, editors and viewers. Not everyone who writes the newsletter should hold the keys.'
		}
	];
</script>

<svelte:head>
	<link
		rel="stylesheet"
		href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&display=swap"
	/>
</svelte:head>

{#snippet tile(sender: Sender)}
	{#if sender === 'th'}
		<span class="tile tile--th" aria-hidden="true">TH</span>
	{:else if sender === 'pv'}
		<span class="tile tile--pv" aria-hidden="true">PV</span>
	{:else}
		<span class="tile tile--staff" aria-hidden="true">
			<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor">
				<path d="M4 20l1-5L16 4l4 4L9 19z" stroke-width="2.4" stroke-linejoin="round" />
			</svg>
		</span>
	{/if}
{/snippet}

{#snippet seal(size: number)}
	<svg viewBox="0 0 64 64" width={size} height={size} aria-hidden="true">
		<rect width="64" height="64" rx="17" fill="#0B7A85" />
		<rect x="10" y="16" width="44" height="31" rx="5" fill="#FFD2B5" />
		<path
			d="M12.5 19.5L32 34L51.5 19.5"
			fill="none"
			stroke="#0B7A85"
			stroke-width="3"
			stroke-linecap="round"
			stroke-linejoin="round"
		/>
		<circle cx="32" cy="34" r="7.5" fill="#0B7A85" />
		<path
			d="M32 30.2l1.2 2.5 2.7.4-2 1.9.5 2.7-2.4-1.3-2.4 1.3.5-2.7-2-1.9 2.7-.4z"
			fill="#FFD2B5"
		/>
	</svg>
{/snippet}

<div class="po">
	<header class="hero">
		<div class="airmail" aria-hidden="true"></div>
		{#if !embedded}
			<a class="back" href="/"><span aria-hidden="true">←</span> Hamlet</a>
		{/if}
		<div class="hero-inner">
			<div class="hero-text">
				<div class="name">
					{@render seal(56)}
					<div>
						<h1>Post Office</h1>
						<p class="kicker">A Hamlet building · email, Telegram and notifications</p>
					</div>
				</div>
				<p class="tagline">Write it once. It reaches each person their way.</p>
				<p class="lede">
					Post Office sends your organization’s messages: the newsletter you write, and the receipts
					and reminders your other buildings send for you. Each reader gets it in their language, on
					the channel they picked, and only if they said yes.
				</p>
				<ul class="chips">
					<li>Free and open source</li>
					<li>Self-hosted</li>
					<li>Replaces listmonk</li>
					<li>Works with Town Hall, Pavilion and Switchboard</li>
				</ul>
				<div class="actions">
					<a class="btn btn--teal" href="https://github.com/Hamlet-apps/Post-Office"
						>View on GitHub</a
					>
					<a class="btn" href="#po-start">Quick start</a>
				</div>
			</div>

			<!-- An envelope on the counter, addressed to everyone. -->
			<div class="envelope" aria-hidden="true">
				<div class="flap"></div>
				<div class="stamp">{@render seal(54)}</div>
				<svg class="postmark" viewBox="0 0 120 70" width="132" height="77">
					<g fill="none" stroke="currentColor" stroke-width="2">
						<circle cx="34" cy="35" r="26" />
						<circle cx="34" cy="35" r="19" />
						<path
							d="M62 20q7-6 14 0t14 0 14 0 14 0M62 30q7-6 14 0t14 0 14 0 14 0M62 40q7-6 14 0t14 0 14 0 14 0M62 50q7-6 14 0t14 0 14 0 14 0"
						/>
					</g>
					<text x="34" y="33" text-anchor="middle">HAMLET</text>
					<text x="34" y="44" text-anchor="middle">P.O.</text>
				</svg>
				<div class="address">
					<span class="to">To</span>
					<span class="line">Everyone on your lists</span>
					<span class="line">In their own language</span>
					<span class="line">By email, Telegram or a notification</span>
				</div>
			</div>
		</div>
	</header>

	<section class="desk-band" aria-labelledby="po-try">
		<div class="wrap">
			<div class="band-head">
				<h2 id="po-try">Try the sorting desk</h2>
				<p>Pick a message, send it, and see how it lands for four different people.</p>
			</div>
			<div class="desk">
				<div class="outgoing">
					<h3>On the desk</h3>
					<div class="picks" role="radiogroup" aria-label="Message to send">
						{#each mail as m (m.id)}
							<button
								type="button"
								class="pick"
								class:on={chosen === m.id}
								role="radio"
								aria-checked={chosen === m.id}
								onclick={() => (chosen = m.id)}
							>
								{@render tile(m.sender)}
								<span class="pick-text">
									<span class="pick-from">{m.from}</span>
									<span class="pick-label">{m.label}</span>
								</span>
								<span class="kind" class:kind--app={!m.news}>{m.news ? 'News' : 'About them'}</span>
							</button>
						{/each}
					</div>
					<button type="button" class="send" onclick={send}>
						Send
						<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
							<path d="M2 12L22 3l-6 18-4-7z" fill="currentColor" />
						</svg>
					</button>
					<p class="tally" aria-live="polite">{tally}</p>
				</div>

				<div class="holes">
					{#key run}
						{#each readers as r, i (r.name)}
							{@const text = sent.text[r.lang]}
							{@const held = 'newsOff' in r && sent.news}
							<article class="hole" style:--i={i}>
								<header>
									<span class="who">{r.name}</span>
									<span class="reads">reads {r.reads} · {r.by}</span>
								</header>
								<div class="slot">
									{#if held}
										<div class="letter held">
											<strong>Held back</strong>
											<span>Sam turned news off.</span>
										</div>
									{:else if r.channel === 'telegram'}
										<div class="letter tg">
											<span class="tg-bot">Maple Grove bot</span>
											<strong>{text.title}</strong>
											<span>{text.body}</span>
											<span class="tg-button">{text.button}</span>
										</div>
									{:else if r.channel === 'push'}
										<div class="letter push">
											<span class="push-app">
												<span class="push-icon" class:push-icon--pv={sent.app === 'Pavilion'}
												></span>{sent.app} · now
											</span>
											<strong>{text.title}</strong>
											<span>{text.body}</span>
										</div>
									{:else}
										<div class="letter mail">
											<span class="mail-from">Maple Grove Community Centre</span>
											<strong>{text.title}</strong>
											<span>{text.body}</span>
											<span class="mail-button">{text.button}</span>
										</div>
									{/if}
								</div>
							</article>
						{/each}
					{/key}
				</div>
			</div>
			<p class="note">
				This is a toy with made-up people. In the real thing you write each language in its own tab,
				and readers choose their channels on a page of their own.
			</p>
		</div>
	</section>

	<section class="kinds" aria-labelledby="po-kinds">
		<div class="wrap">
			<h2 id="po-kinds">What goes through the Post Office</h2>
			<div class="kind-grid">
				{#each kinds as k (k.tag)}
					<article>
						<span class="tag">{k.tag}</span>
						<h3>{k.title}</h3>
						<p>{k.text}</p>
					</article>
				{/each}
			</div>
		</div>
	</section>

	<section class="counter" aria-labelledby="po-bot">
		<div class="wrap counter-grid">
			<div class="counter-text">
				<h2 id="po-bot">The counter is open on Telegram</h2>
				<p>
					Most email tools stop at sending. Post Office also listens. Give your bot a command and
					decide what answers it: a Switchboard workflow that asks another building, or any web
					address you choose.
				</p>
				<ul class="ticks">
					<li>/start, /settings and /help work out of the box</li>
					<li>Replies can carry buttons, and the conversation stays open for a day</li>
					<li>A workflow can ask a question and wait for the answer</li>
				</ul>
				<p class="try">Try it. Send the bot a command:</p>
				<div class="cmds">
					{#each commands as c (c.name)}
						<button type="button" onclick={() => command(c.name)}>{c.name}</button>
					{/each}
				</div>
			</div>
			<div class="phone">
				<div class="phone-top">
					<span class="avatar" aria-hidden="true">MG</span>
					<span>
						<strong>Maple Grove bot</strong>
						<small>bot</small>
					</span>
				</div>
				<div class="phone-screen" bind:this={screen} aria-live="polite">
					{#each chat as b (b.id)}
						<div class="bubble bubble--{b.who}">
							<span>{b.text}</span>
							{#if b.route}<small>{b.route}</small>{/if}
						</div>
						{#if b.buttons}
							<div class="replies">
								{#each b.buttons as label (label)}
									<button type="button" onclick={() => press(label)}>{label}</button>
								{/each}
							</div>
						{/if}
					{/each}
				</div>
			</div>
		</div>
	</section>

	<section class="screens" aria-labelledby="po-screens">
		<div class="wrap">
			<h2 id="po-screens">Behind the counter</h2>
			<p class="sub">These screenshots show Post Office with a made-up community centre.</p>
			<div class="screen-grid">
				{#each screens as s (s.src)}
					<figure>
						<div class="photo">
							<img
								src="/img/post-office/{s.src}.webp"
								alt={s.alt}
								width="1440"
								height="900"
								loading="lazy"
							/>
						</div>
						<figcaption>
							<h3>{s.title}</h3>
							<p>{s.text}</p>
						</figcaption>
					</figure>
				{/each}
			</div>
		</div>
	</section>

	<section class="manners" aria-labelledby="po-manners">
		<div class="wrap">
			<h2 id="po-manners">Good manners, built in</h2>
			<p class="sub">The parts of sending mail that are easy to get wrong.</p>
			<div class="stamp-grid">
				{#each manners as m, i (m.title)}
					<article class="perforated">
						<span class="value" aria-hidden="true">{i + 1}</span>
						<h3>{m.title}</h3>
						<p>{m.text}</p>
					</article>
				{/each}
			</div>
		</div>
	</section>

	<section class="start" aria-labelledby="po-start">
		<div class="wrap start-grid">
			<div>
				<h2 id="po-start">Quick start</h2>
				<p>
					Post Office ships as a Docker image. Start it, open its address, and the first visit walks
					you through four steps: your organization, your login, a sender and a first list.
				</p>
				<div class="terminal">
					<div>
						<span class="prompt">$</span> git clone https://github.com/Hamlet-apps/Post-Office
					</div>
					<div><span class="prompt">$</span> cd Post-Office</div>
					<div><span class="prompt">$</span> cp .env.example .env</div>
					<div class="comment"># set SECRET_KEY, ENCRYPTION_KEY and PUBLIC_URL in .env</div>
					<div><span class="prompt">$</span> docker compose up -d</div>
					<div class="comment gap">
						# to look around first, fill it with a made-up community centre
					</div>
					<div>
						<span class="prompt">$</span> docker compose exec web python manage.py seed_demo
					</div>
				</div>
			</div>
			<div class="early">
				<h3>What’s in the box</h3>
				<ul>
					<li>Campaigns and app messages by email, Telegram and notification</li>
					<li>The block editor, with templates from Town Hall and Pavilion</li>
					<li>Telegram commands, alone or through Switchboard</li>
					<li>Sign-up form, consent records and the reader’s preferences page</li>
					<li>Outbox, reports and bounce handling</li>
				</ul>
				<p>Not built yet:</p>
				<ul class="later">
					<li>One village sign-in through the Gatehouse</li>
					<li>Staff screens in Ukrainian and French. What readers see already is.</li>
					<li>Picking an audience by rules instead of lists</li>
					<li>Text messages</li>
				</ul>
			</div>
		</div>
	</section>

	<footer>
		<div class="airmail" aria-hidden="true"></div>
		<p>Made for whoever writes the newsletter after everyone else has gone home.</p>
	</footer>
</div>

<style>
	.po {
		--teal: #0b7a85;
		--teal-deep: #085e66;
		--teal-tint: #ddf0f1;
		--peach: #ffd2b5;
		--peach-deep: #94461a;
		--coral: #ee8a5a;
		--box: #d9573f;
		--ground: #f3f0eb;
		--card: #fffdf9;
		--rule: #dcd5c9;
		--po-ink: #1b1f2a;
		--soft: #555b6b;
		--head: 'Bricolage Grotesque', var(--font-body);
		font-family: var(--font-body);
		color: var(--po-ink);
		background: var(--ground);
	}
	.po :where(h1, h2, h3, p, ul, figure) {
		margin: 0;
	}
	.po :where(ul) {
		padding: 0;
		list-style: none;
	}
	.po :where(h1, h2, h3) {
		font-family: var(--head);
		letter-spacing: -0.01em;
	}
	.po button {
		font-family: inherit;
	}
	.wrap {
		max-width: 1160px;
		margin: 0 auto;
		padding: 0 28px;
	}
	.airmail {
		height: 12px;
		background: repeating-linear-gradient(
			-45deg,
			var(--teal) 0 18px,
			var(--ground) 18px 30px,
			var(--coral) 30px 48px,
			var(--ground) 48px 60px
		);
	}
	h2 {
		font-size: 34px;
		font-weight: 800;
		line-height: 1.15;
	}
	.sub {
		margin-top: 8px;
		color: var(--soft);
		font-size: 16px;
	}

	/* Hero */
	.hero {
		position: relative;
		overflow: hidden;
		background:
			radial-gradient(circle at 88% 120%, var(--peach) 0 260px, transparent 261px), var(--ground);
	}
	.back {
		position: absolute;
		left: 28px;
		top: 32px;
		font-weight: 800;
		font-size: 14px;
		color: var(--teal-deep);
		text-decoration: none;
	}
	.back:hover {
		text-decoration: underline;
	}
	.hero-inner {
		max-width: 1160px;
		margin: 0 auto;
		padding: 76px 28px 72px;
		display: grid;
		grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
		gap: 48px;
		align-items: center;
	}
	.name {
		display: flex;
		align-items: center;
		gap: 16px;
	}
	h1 {
		font-size: 52px;
		font-weight: 800;
		line-height: 1;
	}
	.kicker {
		margin-top: 6px;
		font-size: 14px;
		font-weight: 700;
		color: var(--teal-deep);
	}
	.tagline {
		margin-top: 28px;
		font-family: var(--head);
		font-size: 36px;
		font-weight: 700;
		line-height: 1.15;
		letter-spacing: -0.015em;
		max-width: 16em;
	}
	.lede {
		margin-top: 18px;
		font-size: 17.5px;
		line-height: 1.65;
		color: #353b4a;
		max-width: 36em;
	}
	.chips {
		margin-top: 22px;
		display: flex;
		flex-wrap: wrap;
		gap: 8px;
	}
	.chips li {
		padding: 5px 12px;
		border-radius: 999px;
		background: var(--teal-tint);
		color: var(--teal-deep);
		font-size: 13px;
		font-weight: 700;
	}
	.actions {
		margin-top: 28px;
		display: flex;
		flex-wrap: wrap;
		gap: 12px;
	}
	.btn {
		display: inline-flex;
		align-items: center;
		padding: 12px 20px;
		border-radius: 12px;
		border: 2px solid var(--po-ink);
		background: var(--card);
		color: var(--po-ink);
		font-weight: 800;
		font-size: 15px;
		text-decoration: none;
	}
	.btn:hover {
		background: #fff;
		color: var(--po-ink);
	}
	.btn--teal {
		background: var(--teal);
		border-color: var(--teal);
		color: #fff;
	}
	.btn--teal:hover {
		background: var(--teal-deep);
		border-color: var(--teal-deep);
		color: #fff;
	}

	.envelope {
		position: relative;
		aspect-ratio: 3 / 2;
		max-width: 440px;
		width: 100%;
		justify-self: center;
		box-sizing: border-box;
		background: var(--card);
		border: 2px solid var(--po-ink);
		border-radius: 10px;
		box-shadow: 10px 12px 0 rgba(8, 94, 102, 0.22);
		transform: rotate(-3deg);
		overflow: hidden;
	}
	.envelope::before {
		content: '';
		position: absolute;
		inset: 0;
		border: 9px solid transparent;
		border-image: repeating-linear-gradient(
				-45deg,
				var(--teal) 0 12px,
				var(--card) 12px 20px,
				var(--coral) 20px 32px,
				var(--card) 32px 40px
			)
			9;
	}
	.flap {
		position: absolute;
		left: 9px;
		right: 9px;
		top: 9px;
		height: 44%;
		background: linear-gradient(var(--ground), var(--card));
		clip-path: polygon(0 0, 100% 0, 50% 100%);
		opacity: 0.9;
	}
	.stamp {
		position: absolute;
		right: 26px;
		top: 26px;
		padding: 7px;
		background: var(--peach);
		/* Perforated edge: dots of the envelope's paper bite into the stamp. */
		border: 6px dotted var(--card);
		transform: rotate(4deg);
	}
	.stamp :global(svg) {
		display: block;
	}
	.postmark {
		position: absolute;
		right: 64px;
		top: 34px;
		color: var(--teal-deep);
		opacity: 0.55;
		transform: rotate(-12deg);
	}
	.postmark text {
		font-family: var(--head);
		font-size: 8.5px;
		font-weight: 800;
		fill: currentColor;
	}
	.address {
		position: absolute;
		left: 12%;
		bottom: 15%;
		display: flex;
		flex-direction: column;
		gap: 7px;
	}
	.address .to {
		font-size: 11px;
		font-weight: 800;
		letter-spacing: 0.12em;
		text-transform: uppercase;
		color: var(--peach-deep);
	}
	.address .line {
		font-family: var(--head);
		font-size: 19px;
		font-weight: 700;
		padding-bottom: 3px;
		border-bottom: 1.5px solid var(--rule);
	}

	/* The sorting desk */
	.desk-band {
		background: var(--teal-deep);
		color: #fff;
		padding: 64px 0 56px;
	}
	.band-head {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		gap: 6px 18px;
	}
	.band-head p {
		color: #bfe3e6;
		font-size: 16px;
	}
	.desk {
		margin-top: 28px;
		display: grid;
		grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.2fr);
		gap: 22px;
	}
	.outgoing {
		padding: 22px;
		border-radius: 18px;
		background: var(--ground);
		color: var(--po-ink);
		display: flex;
		flex-direction: column;
	}
	.outgoing h3,
	.early h3 {
		font-size: 20px;
		font-weight: 800;
	}
	.picks {
		margin-top: 14px;
		display: flex;
		flex-direction: column;
		gap: 10px;
	}
	.pick {
		display: flex;
		align-items: center;
		gap: 12px;
		padding: 11px 12px;
		border: 2px solid var(--rule);
		border-radius: 14px;
		background: var(--card);
		color: inherit;
		text-align: left;
		cursor: pointer;
	}
	.pick:hover {
		border-color: var(--teal);
	}
	.pick.on {
		border-color: var(--teal);
		background: var(--teal-tint);
		box-shadow: 0 0 0 2px var(--teal);
	}
	.pick:focus-visible,
	.send:focus-visible,
	.cmds button:focus-visible,
	.replies button:focus-visible {
		outline: 3px solid var(--coral);
		outline-offset: 2px;
	}
	.pick-text {
		flex: 1;
		min-width: 0;
		display: flex;
		flex-direction: column;
	}
	.pick-from {
		font-size: 12px;
		font-weight: 700;
		color: var(--soft);
	}
	.pick-label {
		font-size: 15.5px;
		font-weight: 800;
	}
	.kind {
		flex: none;
		padding: 3px 9px;
		border-radius: 999px;
		background: var(--peach);
		color: var(--peach-deep);
		font-size: 11.5px;
		font-weight: 800;
	}
	.kind--app {
		background: var(--teal);
		color: #fff;
	}
	.tile {
		flex: none;
		width: 34px;
		height: 34px;
		border-radius: 10px;
		display: inline-flex;
		align-items: center;
		justify-content: center;
		font-size: 12px;
		font-weight: 800;
	}
	.tile--th {
		background: #2b3a67;
		color: #f6e9d2;
	}
	.tile--pv {
		background: #1f4a3a;
		color: #f4a93b;
	}
	.tile--staff {
		background: var(--peach);
		color: var(--peach-deep);
	}
	.send {
		margin-top: 16px;
		display: inline-flex;
		align-items: center;
		justify-content: center;
		gap: 10px;
		padding: 14px 20px;
		border: 0;
		border-radius: 14px;
		background: var(--box);
		color: #fff;
		font-size: 17px;
		font-weight: 800;
		cursor: pointer;
		box-shadow: 0 4px 0 #a53c29;
	}
	.send:hover {
		background: #c94d36;
	}
	.send:active {
		transform: translateY(3px);
		box-shadow: 0 1px 0 #a53c29;
	}
	.tally {
		margin-top: 14px;
		font-size: 14px;
		line-height: 1.5;
		color: var(--soft);
	}

	/* Pigeonholes: a wooden rack with a brass label over each slot. */
	.holes {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 12px;
		padding: 12px;
		border-radius: 18px;
		background: #6b4a34;
		box-shadow: inset 0 0 0 3px #543826;
	}
	.hole {
		display: flex;
		flex-direction: column;
		min-height: 196px;
		border-radius: 10px;
		background: #3a271b;
		box-shadow: inset 0 10px 18px rgba(0, 0, 0, 0.45);
		overflow: hidden;
	}
	.hole header {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		gap: 2px 8px;
		margin: 10px 10px 0;
		padding: 5px 10px;
		border-radius: 6px;
		background: linear-gradient(#f1d9a0, #d9b970);
		color: #3a271b;
	}
	.who {
		font-family: var(--head);
		font-size: 15px;
		font-weight: 800;
	}
	.reads {
		font-size: 12px;
		font-weight: 700;
	}
	.slot {
		flex: 1;
		display: flex;
		align-items: flex-end;
		padding: 12px 10px 10px;
	}
	.letter {
		width: 100%;
		box-sizing: border-box;
		display: flex;
		flex-direction: column;
		gap: 3px;
		padding: 11px 13px 12px;
		border-radius: 10px;
		font-size: 13.5px;
		line-height: 1.45;
		animation: land 0.5s cubic-bezier(0.2, 0.9, 0.3, 1.2) both;
		animation-delay: calc(var(--i) * 0.22s + 0.1s);
	}
	.letter strong {
		font-size: 14.5px;
		line-height: 1.3;
	}
	@keyframes land {
		from {
			opacity: 0;
			transform: translateY(-46px) rotate(-5deg);
		}
		to {
			opacity: 1;
			transform: none;
		}
	}
	.mail {
		background: #fff;
		color: var(--po-ink);
		border-top: 5px solid var(--teal);
	}
	.mail-from,
	.tg-bot {
		font-size: 11.5px;
		font-weight: 800;
		color: var(--teal-deep);
	}
	.mail-button {
		align-self: flex-start;
		margin-top: 6px;
		padding: 4px 10px;
		border-radius: 7px;
		background: var(--teal);
		color: #fff;
		font-size: 12px;
		font-weight: 800;
	}
	.tg {
		background: #e7f3ff;
		color: #14263a;
		border-radius: 14px 14px 14px 3px;
	}
	.tg-bot {
		color: #2481cc;
	}
	.tg-button {
		margin-top: 6px;
		padding: 5px 10px;
		border-radius: 8px;
		background: #cfe4f8;
		color: #1d5f96;
		font-size: 12px;
		font-weight: 800;
		text-align: center;
	}
	.push {
		background: rgba(27, 31, 42, 0.92);
		color: #fff;
		border-radius: 16px;
	}
	.push-app {
		display: flex;
		align-items: center;
		gap: 7px;
		font-size: 11.5px;
		font-weight: 700;
		color: #c9cfdb;
	}
	.push-icon {
		width: 14px;
		height: 14px;
		border-radius: 4px;
		background: #2b3a67;
		box-shadow: inset 0 0 0 1.5px #f6e9d2;
	}
	.push-icon--pv {
		background: #1f4a3a;
		box-shadow: inset 0 0 0 1.5px #f4a93b;
	}
	.held {
		background: none;
		border: 2px dashed #a98a6c;
		color: #e2cfb6;
	}
	.note {
		margin-top: 18px;
		font-size: 14px;
		color: #bfe3e6;
	}

	/* What goes through */
	.kinds {
		padding: 72px 0;
	}
	.kind-grid {
		margin-top: 28px;
		display: grid;
		grid-template-columns: repeat(4, minmax(0, 1fr));
		gap: 16px;
	}
	.kind-grid article {
		padding: 20px 20px 22px;
		border-radius: 16px;
		background: var(--card);
		border: 1.5px solid var(--rule);
	}
	.kind-grid article:nth-child(even) {
		transform: translateY(14px);
	}
	.tag {
		display: inline-block;
		padding: 3px 10px;
		border-radius: 999px;
		background: var(--peach);
		color: var(--peach-deep);
		font-size: 12px;
		font-weight: 800;
	}
	.kind-grid h3 {
		margin-top: 12px;
		font-size: 21px;
		font-weight: 800;
		line-height: 1.2;
	}
	.kind-grid p {
		margin-top: 8px;
		font-size: 15px;
		line-height: 1.6;
		color: #353b4a;
	}

	/* The Telegram counter */
	.counter {
		padding: 72px 0;
		background: var(--peach);
	}
	.counter-grid {
		display: grid;
		grid-template-columns: minmax(0, 1.1fr) minmax(0, 0.9fr);
		gap: 48px;
		align-items: center;
	}
	.counter-text > p {
		margin-top: 14px;
		font-size: 17px;
		line-height: 1.65;
		max-width: 34em;
	}
	.ticks {
		margin-top: 16px;
		display: flex;
		flex-direction: column;
		gap: 8px;
	}
	.ticks li,
	.early li {
		position: relative;
		padding-left: 26px;
		font-size: 15.5px;
		line-height: 1.5;
	}
	.ticks li::before,
	.early li::before {
		content: '';
		position: absolute;
		left: 2px;
		top: 0.42em;
		width: 12px;
		height: 6px;
		border-left: 3px solid var(--teal-deep);
		border-bottom: 3px solid var(--teal-deep);
		transform: rotate(-45deg);
	}
	.counter-text .try {
		margin-top: 26px;
		font-weight: 800;
	}
	.cmds {
		margin-top: 10px;
		display: flex;
		flex-wrap: wrap;
		gap: 10px;
	}
	.cmds button {
		padding: 10px 16px;
		border: 2px solid var(--po-ink);
		border-radius: 12px;
		background: var(--card);
		color: var(--po-ink);
		font-family: var(--font-mono);
		font-size: 15px;
		font-weight: 700;
		cursor: pointer;
		box-shadow: 3px 3px 0 var(--po-ink);
	}
	.cmds button:hover {
		background: #fff;
	}
	.cmds button:active {
		transform: translate(2px, 2px);
		box-shadow: 1px 1px 0 var(--po-ink);
	}
	.phone {
		justify-self: center;
		width: 100%;
		max-width: 340px;
		box-sizing: border-box;
		padding: 10px;
		border-radius: 34px;
		background: var(--po-ink);
		box-shadow: 12px 14px 0 rgba(148, 70, 26, 0.3);
	}
	.phone-top {
		display: flex;
		align-items: center;
		gap: 10px;
		padding: 12px 14px;
		border-radius: 24px 24px 0 0;
		background: var(--teal);
		color: #fff;
		font-size: 14.5px;
	}
	.phone-top span:last-child {
		display: flex;
		flex-direction: column;
		line-height: 1.2;
	}
	.phone-top small {
		font-size: 12px;
		color: #bfe3e6;
	}
	.avatar {
		width: 34px;
		height: 34px;
		border-radius: 50%;
		background: var(--peach);
		color: var(--peach-deep);
		display: flex;
		align-items: center;
		justify-content: center;
		font-size: 12px;
		font-weight: 800;
	}
	.phone-screen {
		height: 380px;
		overflow-y: auto;
		box-sizing: border-box;
		padding: 14px 12px;
		border-radius: 0 0 24px 24px;
		background: var(--teal-tint);
		display: flex;
		flex-direction: column;
		gap: 8px;
		scrollbar-width: thin;
	}
	.bubble {
		max-width: 84%;
		padding: 8px 12px;
		font-size: 14.5px;
		line-height: 1.45;
		display: flex;
		flex-direction: column;
		gap: 4px;
		animation: pop 0.25s ease-out both;
	}
	.bubble--me {
		align-self: flex-end;
		border-radius: 16px 16px 4px 16px;
		background: var(--teal);
		color: #fff;
		font-family: var(--font-mono);
		font-size: 13.5px;
	}
	.bubble--bot {
		align-self: flex-start;
		border-radius: 16px 16px 16px 4px;
		background: #fff;
		color: var(--po-ink);
		animation-delay: 0.3s;
	}
	.bubble small {
		font-size: 11px;
		font-weight: 700;
		color: var(--teal-deep);
	}
	.replies {
		align-self: flex-start;
		display: flex;
		gap: 6px;
		animation: pop 0.25s ease-out 0.45s both;
	}
	.replies button {
		padding: 7px 12px;
		border: 0;
		border-radius: 10px;
		background: rgba(11, 122, 133, 0.18);
		color: var(--teal-deep);
		font-size: 13.5px;
		font-weight: 800;
		cursor: pointer;
	}
	.replies button:hover {
		background: rgba(11, 122, 133, 0.3);
	}
	@keyframes pop {
		from {
			opacity: 0;
			transform: translateY(8px);
		}
		to {
			opacity: 1;
			transform: none;
		}
	}

	/* Screenshots, pinned up like photographs */
	.screens {
		padding: 72px 0;
	}
	.screen-grid {
		margin-top: 30px;
		display: grid;
		grid-template-columns: repeat(3, minmax(0, 1fr));
		gap: 30px 24px;
	}
	.photo {
		padding: 8px 8px 0;
		background: #fff;
		border: 1.5px solid var(--rule);
		border-radius: 6px;
		box-shadow: 0 10px 22px rgba(27, 31, 42, 0.12);
	}
	figure:nth-child(odd) .photo {
		transform: rotate(-0.8deg);
	}
	figure:nth-child(even) .photo {
		transform: rotate(0.7deg);
	}
	.photo img {
		display: block;
		width: 100%;
		height: auto;
		border: 1px solid var(--rule);
		box-sizing: border-box;
	}
	.photo::after {
		content: '';
		display: block;
		height: 8px;
	}
	figcaption {
		margin-top: 14px;
	}
	figcaption h3 {
		font-size: 19px;
		font-weight: 800;
	}
	figcaption p {
		margin-top: 4px;
		font-size: 15px;
		line-height: 1.55;
		color: #353b4a;
	}

	/* Manners, as a sheet of stamps */
	.manners {
		padding: 72px 0;
		background: var(--teal-tint);
	}
	.stamp-grid {
		margin-top: 28px;
		display: grid;
		grid-template-columns: repeat(3, minmax(0, 1fr));
		gap: 18px;
	}
	.perforated {
		position: relative;
		padding: 18px 18px 20px;
		background: var(--card);
		border: 8px dotted var(--teal-tint);
	}
	.perforated::before {
		content: '';
		position: absolute;
		inset: 4px;
		border: 1.5px solid var(--teal);
		opacity: 0.35;
		pointer-events: none;
	}
	.value {
		position: absolute;
		right: 22px;
		top: 16px;
		font-family: var(--head);
		font-size: 30px;
		font-weight: 800;
		color: var(--coral);
	}
	.perforated h3 {
		font-size: 20px;
		font-weight: 800;
		padding-right: 30px;
	}
	.perforated p {
		margin-top: 8px;
		font-size: 15px;
		line-height: 1.6;
		color: #353b4a;
	}

	/* Quick start */
	.start {
		padding: 72px 0;
	}
	.start-grid {
		display: grid;
		grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
		gap: 40px;
		align-items: start;
	}
	.start-grid > div > p {
		margin-top: 12px;
		font-size: 16.5px;
		line-height: 1.65;
	}
	.terminal {
		margin-top: 20px;
		padding: 18px 20px;
		border-radius: 14px;
		background: var(--po-ink);
		color: #e8edf5;
		font-family: var(--font-mono);
		font-size: 13.5px;
		line-height: 1.9;
		overflow-x: auto;
		white-space: nowrap;
	}
	.prompt {
		color: var(--coral);
		margin-right: 8px;
	}
	.comment {
		color: #8e97aa;
	}
	.comment.gap {
		margin-top: 10px;
	}
	.early {
		padding: 24px;
		border-radius: 16px;
		background: var(--card);
		border: 1.5px solid var(--rule);
	}
	.early ul {
		margin-top: 12px;
		display: flex;
		flex-direction: column;
		gap: 8px;
	}
	.early p {
		margin-top: 20px;
		font-weight: 800;
	}
	.early .later li::before {
		width: 10px;
		height: 0;
		top: 0.7em;
		border-left: 0;
		border-bottom: 3px solid var(--coral);
		transform: none;
	}

	footer {
		background: var(--card);
	}
	footer p {
		padding: 26px 28px 30px;
		text-align: center;
		font-family: var(--head);
		font-size: 17px;
		font-weight: 700;
		color: var(--teal-deep);
	}

	@media (max-width: 980px) {
		.hero-inner,
		.desk,
		.counter-grid,
		.start-grid {
			grid-template-columns: minmax(0, 1fr);
		}
		.kind-grid,
		.screen-grid,
		.stamp-grid {
			grid-template-columns: repeat(2, minmax(0, 1fr));
		}
		.kind-grid article:nth-child(even) {
			transform: none;
		}
		.hero-inner {
			padding-top: 84px;
		}
	}
	@media (max-width: 620px) {
		h1 {
			font-size: 40px;
		}
		h2 {
			font-size: 28px;
		}
		.tagline {
			font-size: 28px;
		}
		.kind-grid,
		.screen-grid,
		.stamp-grid,
		.holes {
			grid-template-columns: minmax(0, 1fr);
		}
		.hole {
			min-height: 0;
		}
		.wrap,
		.hero-inner {
			padding-left: 18px;
			padding-right: 18px;
		}
		.back {
			left: 18px;
		}
		.address .line {
			font-size: 15px;
		}
		.postmark {
			display: none;
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.letter,
		.bubble,
		.replies {
			animation: none;
		}
	}
</style>
