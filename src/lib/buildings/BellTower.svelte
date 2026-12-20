<!--
  Bell Tower's page. It looks like the app does: warm paper, white rounded
  cards, a near-black rail, and orange for the one thing to press. The toy at
  the top is a list with a pager beside it; add a task and the pager buzzes.
  Further down, the jingle editor chooses what that buzz sounds like.
-->
<script lang="ts">
	import { onDestroy } from 'svelte';

	interface Props {
		/** True when shown inside a village map window instead of as its own page. */
		embedded?: boolean;
	}

	let { embedded = false }: Props = $props();

	// ---- The list -------------------------------------------------------------
	type Who = 'SB' | 'DL' | 'PN';

	interface Task {
		id: number;
		title: string;
		who?: Who;
		due?: string;
		done: boolean;
	}

	const people: Record<Who, string> = { SB: 'Sofiia', DL: 'Danylo', PN: 'Priya' };

	let nextId = 6;
	let tasks = $state<Task[]>([
		{ id: 1, title: 'Fry onions for the topping', who: 'DL', due: '11:00', done: false },
		{ id: 2, title: 'Refill the sour cream station', who: 'PN', due: '11:45', done: false },
		{ id: 3, title: 'Start the cherry batch', who: 'SB', due: '1:00', done: false },
		{ id: 4, title: 'Check the borshch pot', due: '1:30', done: false },
		{ id: 5, title: 'Light the boilers', who: 'DL', done: true }
	]);

	const extras: { title: string; who?: Who }[] = [
		{ title: 'Boil 200 more potato varenyky', who: 'SB' },
		{ title: 'Bring more dill from the walk-in', who: 'PN' },
		{ title: 'Fry another pan of onions', who: 'DL' },
		{ title: 'Taste the mushroom gravy', who: 'SB' }
	];

	let draft = $state('');
	let follow = $state<'list' | 'person'>('list');
	// Counts buzzes, so the pager shakes again each time.
	let buzz = $state(0);
	let said = $state('Add a task and watch the pager.');

	const doneCount = $derived(tasks.filter((t) => t.done).length);
	const onPager = $derived(
		tasks.filter((t) => !t.done && (follow === 'list' || t.who === 'SB')).reverse()
	);
	const unused = $derived(extras.filter((e) => !tasks.some((t) => t.title === e.title)));

	function add(title: string, who?: Who) {
		const clean = title.trim().slice(0, 60);
		if (!clean) return;
		tasks = [...tasks, { id: nextId++, title: clean, who, done: false }].slice(-9);
		draft = '';
		if (follow === 'list' || who === 'SB') {
			buzz += 1;
			play(steps);
			said = `The pager buzzed for “${clean}”. It plays a sound once per task.`;
		} else {
			said = `“${clean}” isn’t Sofiia’s, so her pager stays quiet.`;
		}
	}

	function toggle(id: number) {
		tasks = tasks.map((t) => (t.id === id ? { ...t, done: !t.done } : t));
	}

	// Holding the pager's middle button checks off the task at the top.
	function checkOffTop() {
		const top = onPager[0];
		if (!top) return;
		toggle(top.id);
		said = `Checked off “${top.title}” from the pager.`;
	}

	// ---- Jingles: the app's own grid, 8 notes by 16 steps -----------------------
	const NOTES = ['C6', 'B5', 'A5', 'G5', 'F5', 'E5', 'D5', 'C5'];
	const FREQS = [1047, 988, 880, 784, 698, 659, 587, 523];
	const STEP_SECONDS = 60 / 132 / 4;
	const rest = (n: number) => Array<number>(n).fill(-1);

	// The five jingles a new Bell Tower starts with. Each entry is the row that sounds, or -1.
	const jingles = [
		{ name: 'Bell Tower chime', steps: [0, -1, 3, -1, 5, -1, 7, ...rest(9)] },
		{ name: 'Gentle', steps: [7, -1, -1, 5, ...rest(12)] },
		{ name: 'Urgent', steps: [0, -1, 0, -1, 0, -1, -1, -1, 0, -1, 0, -1, 0, -1, -1, -1] },
		{ name: 'Triple beep', steps: [3, -1, 3, -1, 3, ...rest(11)] },
		{ name: 'Order up', steps: [7, -1, 5, -1, 3, -1, 0, 0, -1, -1, 0, ...rest(5)] }
	];

	let steps = $state([...jingles[0].steps]);
	let sound = $state(true);
	let audio: AudioContext | undefined;

	const jingleName = $derived(
		jingles.find((j) => j.steps.every((s, i) => s === steps[i]))?.name ?? 'Your own jingle'
	);

	function play(tune: number[]) {
		if (!sound || typeof AudioContext === 'undefined') return;
		audio ??= new AudioContext();
		void audio.resume();
		const start = audio.currentTime + 0.03;
		tune.forEach((row, i) => {
			if (row < 0 || !audio) return;
			const at = start + i * STEP_SECONDS;
			const osc = audio.createOscillator();
			const gain = audio.createGain();
			osc.type = 'square';
			osc.frequency.value = FREQS[row];
			gain.gain.setValueAtTime(0.05, at);
			gain.gain.setValueAtTime(0, at + STEP_SECONDS * 0.9);
			osc.connect(gain).connect(audio.destination);
			osc.start(at);
			osc.stop(at + STEP_SECONDS);
		});
	}

	function pick(tune: number[]) {
		steps = [...tune];
		play(steps);
	}

	// One note at a time: tapping a step replaces the note in that column.
	function tap(row: number, col: number) {
		steps[col] = steps[col] === row ? -1 : row;
		if (steps[col] >= 0) play([steps[col]]);
	}

	onDestroy(() => void audio?.close());

	// ---- Copy -----------------------------------------------------------------
	const shape = [
		{
			tag: 'Project',
			title: 'One event, or one job',
			text: 'A festival, a catering order, the daily kitchen. It has dates, a place, and every list that belongs to it. When the event is over, it archives itself.'
		},
		{
			tag: 'List',
			title: 'One for each team',
			text: 'A planning list for the organizers and a list for each role: kitchen, front of house, set-up crew. You share each list with the people who need it. A list can also stand on its own.'
		},
		{
			tag: 'Section',
			title: 'Stages, when you want them',
			text: 'Before the day, on the day, afterwards. Or to do, doing, done. Planning lists use sections; short role lists stay flat.'
		},
		{
			tag: 'Task',
			title: 'Who, by when',
			text: 'A person, a due time or just a day, notes, subtasks, comments and a tag. It also says where it came from: made here, or sent by Town Hall or Pavilion.'
		}
	];

	const screens = [
		{
			src: 'project',
			title: 'A project',
			text: 'Every list for one event, how far along each is, the pagers that follow them and what just happened.',
			alt: 'The Varenyky Festival project: four list cards with progress bars, a list of pagers and an activity feed.'
		},
		{
			src: 'planning',
			title: 'A list with sections',
			text: 'The planning list, split into before the day, on the day and afterwards.',
			alt: 'The Planning list: finished tasks under Before the day, and open tasks under On the day.'
		},
		{
			src: 'task',
			title: 'A task',
			text: 'Who has it, when it is due, subtasks, notes and comments. One button sends it to a pager.',
			alt: 'A task open beside its list, with an assignee, a due time, four subtasks and three comments.'
		},
		{
			src: 'pagers',
			title: 'Pagers',
			text: 'Each pager with what is on its screen now, what it follows, its battery and the last task it acknowledged.',
			alt: 'The Pagers page: four pager cards, each with a preview of its small screen and what it follows.'
		},
		{
			src: 'jingles',
			title: 'The jingle editor',
			text: 'Short tunes on a grid of eight notes and sixteen steps. Pick which one plays for what.',
			alt: 'The jingle editor: a list of jingles and a grid with four notes of the Bell Tower chime filled in.'
		},
		{
			src: 'apps',
			title: 'Connected apps',
			text: 'The other buildings that send tasks here, with switches for what each one may do.',
			alt: 'The Connected apps page: Town Hall, Pavilion and Switchboard, each with four permission switches.'
		}
	];

	const habits = [
		{
			title: 'People see what is theirs',
			text: 'Admins run everything. Planners manage every project, list and pager. Members see only the lists shared with them, and anyone can make a list of their own.'
		},
		{
			title: 'Nothing is thrown away',
			text: 'Finished projects and lists are archived and can be restored. Nothing is deleted unless you switch that on in Settings.'
		},
		{
			title: 'Daily checklists',
			text: 'Mark a project “start fresh each night” and every task in it is un-checked overnight. Opening and closing lists are ready again in the morning.'
		},
		{
			title: 'Tasks from the other buildings',
			text: 'Town Hall sends each event as a project, with a planning list and a list for each role. Pavilion sends the kitchen’s opening and closing checklists.'
		},
		{
			title: 'Apps ask first',
			text: 'A building connects by sending you to Bell Tower to approve it. It then acts as you, minus whatever you switch off for it, and its recent calls are listed.'
		},
		{
			title: 'An API, and MCP',
			text: 'Everything on screen is in the REST API. AI assistants connect over MCP and follow the same rules about who may do what.'
		}
	];
</script>

<svelte:head>
	<link
		rel="stylesheet"
		href="https://fonts.googleapis.com/css2?family=Manrope:wght@600;700;800&display=swap"
	/>
</svelte:head>

{#snippet logo(size: number)}
	<svg viewBox="0 0 120 120" width={size} height={size} aria-hidden="true">
		<rect width="120" height="120" rx="26" fill="#F26B1D" />
		<g fill="#24242A">
			<polygon points="28,46 60,16 92,46" />
			<path fill-rule="evenodd" d="M34 46 H86 V96 H34 Z M46 88 V64 A14 14 0 0 1 74 64 V88 Z" />
			<path d="M52 78 Q52 63 60 63 Q68 63 68 78 L71 81 H49 Z" />
			<circle cx="60" cy="85" r="2.5" />
			<rect x="26" y="94" width="68" height="9" rx="2" />
		</g>
	</svg>
{/snippet}

{#snippet check(done: boolean)}
	<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true">
		{#if done}
			<circle cx="12" cy="12" r="11" fill="#F26B1D" />
			<path
				d="M7 12.5l3.2 3.2L17 9"
				fill="none"
				stroke="#24242A"
				stroke-width="2.6"
				stroke-linecap="round"
				stroke-linejoin="round"
			/>
		{:else}
			<circle cx="12" cy="12" r="10" fill="none" stroke="#9C9AA2" stroke-width="2" />
		{/if}
	</svg>
{/snippet}

<!-- The pager: a small screen and three keys. `rows` is null for the hero's fixed picture. -->
{#snippet pager(title: string, rows: { title: string; who?: string }[], open: number)}
	<div class="screen">
		<div class="screen-head"><span>{title}</span><span>{open} open</span></div>
		{#each rows as row (row.title)}
			<div class="screen-row">
				<i aria-hidden="true">▸</i>
				<span>{row.title}{row.who ? ` · ${row.who}` : ''}</span>
			</div>
		{:else}
			<div class="screen-row"><span>All done</span></div>
		{/each}
	</div>
{/snippet}

<div class="bt">
	<header class="hero">
		{#if !embedded}
			<a class="back" href="/"><span aria-hidden="true">←</span> Hamlet</a>
		{/if}
		<div class="hero-inner">
			<div class="hero-text">
				<div class="name">
					{@render logo(60)}
					<div>
						<h1>Bell Tower</h1>
						<p class="kicker">A Hamlet building · shared to-do lists and pagers · early build</p>
					</div>
				</div>
				<p class="tagline">Every list, in one tower.</p>
				<p class="lede">
					Bell Tower keeps the to-do lists for an event or a working day in one place. Each team
					gets its own list, each person sees what is theirs, and a small pager on the counter
					buzzes when a task lands.
				</p>
				<ul class="chips">
					<li>Free and open source</li>
					<li>Self-hosted</li>
					<li>Works on a phone</li>
					<li>Takes tasks from Town Hall and Pavilion</li>
				</ul>
				<div class="actions">
					<a class="go go--orange" href="https://github.com/Collert/belltower">View on GitHub</a>
					<a class="go" href="#bt-start">Quick start</a>
				</div>
			</div>

			<!-- A project card with a pager leaning on it. -->
			<div class="hero-art" aria-hidden="true">
				<div class="card project">
					<span class="eyebrow">Project · from Town Hall</span>
					<strong>Varenyky Festival</strong>
					<span class="meta">Jun 12–13 · Riverside Park</span>
					<div class="bar"><span style:width="53%"></span></div>
					<span class="count">16 of 30 done</span>
					<div class="lists">
						<span>Planning <b>7/12</b></span>
						<span>Kitchen <b>2/7</b></span>
						<span>Front of house <b>3/5</b></span>
						<span>Set-up crew <b>4/6</b></span>
					</div>
				</div>
				<div class="device device--hero">
					{@render pager(
						'KITCHEN',
						[
							{ title: 'Fry onions for the topping', who: 'Danylo' },
							{ title: 'Refill the sour cream', who: 'Priya' },
							{ title: 'Start the cherry batch', who: 'Sofiia' }
						],
						5
					)}
					<div class="keys"><span></span><span class="mid"></span><span></span></div>
				</div>
			</div>
		</div>
	</header>

	<section class="try-band" aria-labelledby="bt-try">
		<div class="blob" aria-hidden="true"></div>
		<div class="wrap">
			<div class="band-head">
				<h2 id="bt-try">Ring the bell</h2>
				<p>Add a task to the kitchen’s list and the pager on the counter buzzes for it.</p>
			</div>
			<div class="try">
				<div class="card list">
					<div class="list-head">
						<div>
							<span class="eyebrow">Varenyky Festival · role list</span>
							<h3>Kitchen</h3>
						</div>
						<span class="count">{doneCount} of {tasks.length} done</span>
					</div>
					<ul class="rows">
						{#each tasks as t (t.id)}
							<li class:done={t.done}>
								<button
									type="button"
									class="tick"
									aria-pressed={t.done}
									aria-label={t.done ? `Mark “${t.title}” not done` : `Mark “${t.title}” done`}
									onclick={() => toggle(t.id)}>{@render check(t.done)}</button
								>
								<span class="row-title">{t.title}</span>
								{#if t.due && !t.done}<span class="due">{t.due}</span>{/if}
								{#if t.who}
									<span class="avatar" title={people[t.who]}>{t.who}</span>
								{/if}
							</li>
						{/each}
					</ul>
					<form
						class="adder"
						onsubmit={(e) => {
							e.preventDefault();
							add(draft);
						}}
					>
						<label class="sr" for="bt-new-task">A new task for the Kitchen list</label>
						<input
							id="bt-new-task"
							type="text"
							maxlength="60"
							placeholder="Add a task…"
							autocomplete="off"
							bind:value={draft}
						/>
						<button type="submit">Add task</button>
					</form>
					{#if unused.length}
						<div class="ideas">
							<span>Or one of these:</span>
							{#each unused as e (e.title)}
								<button type="button" onclick={() => add(e.title, e.who)}>
									{e.title}{e.who ? ` · ${people[e.who]}` : ''}
								</button>
							{/each}
						</div>
					{/if}
				</div>

				<div class="counter">
					<div class="follows" role="radiogroup" aria-label="What the pager follows">
						<span>The pager follows</span>
						<button
							type="button"
							role="radio"
							aria-checked={follow === 'list'}
							class:on={follow === 'list'}
							onclick={() => (follow = 'list')}>the Kitchen list</button
						>
						<button
							type="button"
							role="radio"
							aria-checked={follow === 'person'}
							class:on={follow === 'person'}
							onclick={() => (follow = 'person')}>Sofiia’s tasks</button
						>
					</div>
					{#key buzz}
						<div class="device" class:buzzing={buzz > 0}>
							{@render pager(
								follow === 'list' ? 'KITCHEN' : 'SOFIIA',
								onPager.slice(0, 3).map((t) => ({ title: t.title, who: t.who && people[t.who] })),
								onPager.length
							)}
							<div class="keys">
								<span></span>
								<button
									type="button"
									class="mid"
									aria-label="The pager’s middle button: check off the top task"
									onclick={checkOffTop}
								></button>
								<span></span>
							</div>
						</div>
					{/key}
					<p class="said" aria-live="polite">{said}</p>
					<div class="controls">
						<button
							type="button"
							class="pill"
							aria-pressed={sound}
							onclick={() => (sound = !sound)}
						>
							Sound {sound ? 'on' : 'off'}
						</button>
						<span>Plays “{jingleName}”. The middle button checks a task off.</span>
					</div>
				</div>
			</div>
			<p class="note">
				This is a toy with a made-up restaurant. A real pager is a small screen with a buzzer that
				asks Bell Tower for its tasks every half minute.
			</p>
		</div>
	</section>

	<section class="shape" aria-labelledby="bt-shape">
		<div class="wrap">
			<h2 id="bt-shape">How a tower is stacked</h2>
			<p class="sub">Project, lists, sections, tasks. Use as many floors as the job needs.</p>
			<div class="floors">
				{#each shape as s, i (s.tag)}
					<article style:--i={i}>
						<span class="tag">{s.tag}</span>
						<h3>{s.title}</h3>
						<p>{s.text}</p>
					</article>
				{/each}
			</div>
		</div>
	</section>

	<section class="pagers" aria-labelledby="bt-pagers">
		<div class="wrap pagers-grid">
			<div class="pagers-text">
				<h2 id="bt-pagers">A pager for the people with their hands full</h2>
				<p>
					Cooks and stage crews don’t check their phones. A pager is a small screen with a buzzer
					that sits where the work is. It shows the next few tasks and plays a short tune when a new
					one arrives.
				</p>
				<ul class="ticks">
					<li>Each pager follows a list, one section of a list, or one person’s tasks</li>
					<li>A sound for a new task, one for an overdue task, and a reminder before it is due</li>
					<li>Quiet hours, with or without an exception for overdue tasks</li>
					<li>Pair it by typing the six-digit code on its screen</li>
					<li>Built from an ESP32, a 1.9 inch screen and a buzzer</li>
				</ul>
			</div>
			<div class="card editor">
				<div class="editor-head">
					<h3>Write its jingle</h3>
					<button type="button" class="play" onclick={() => play(steps)}>
						<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
							<path d="M7 4l13 8-13 8z" fill="currentColor" />
						</svg>
						Play
					</button>
				</div>
				<div class="presets">
					{#each jingles as j (j.name)}
						<button type="button" class:on={jingleName === j.name} onclick={() => pick(j.steps)}>
							{j.name}
						</button>
					{/each}
				</div>
				<div class="grid" role="group" aria-label="Jingle grid: eight notes by sixteen steps">
					{#each NOTES as note, row (note)}
						<span class="note-name" aria-hidden="true">{note}</span>
						{#each steps as s, col (col)}
							<button
								type="button"
								class="cell"
								class:on={s === row}
								class:beat={col % 4 === 0}
								aria-pressed={s === row}
								aria-label="{note}, step {col + 1}"
								onclick={() => tap(row, col)}
							></button>
						{/each}
					{/each}
				</div>
				<p class="hint">
					One note at a time: tapping a step replaces the note in that column. The pager above plays
					whatever you write here.
				</p>
			</div>
		</div>
	</section>

	<section class="screens" aria-labelledby="bt-screens">
		<div class="wrap">
			<h2 id="bt-screens">Inside the tower</h2>
			<p class="sub">
				These screenshots show Bell Tower with a made-up restaurant running a street festival.
			</p>
			<div class="screen-grid">
				{#each screens as s (s.src)}
					<figure>
						<div class="shot">
							<img
								src="/img/bell-tower/{s.src}.webp"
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

	<section class="habits" aria-labelledby="bt-habits">
		<div class="wrap">
			<h2 id="bt-habits">How it behaves</h2>
			<p class="sub">The rules it keeps, so nobody has to remember them.</p>
			<div class="habit-grid">
				{#each habits as h (h.title)}
					<article class="card">
						<h3>{h.title}</h3>
						<p>{h.text}</p>
					</article>
				{/each}
			</div>
		</div>
	</section>

	<section class="start" aria-labelledby="bt-start">
		<div class="wrap start-grid">
			<div>
				<h2 id="bt-start">Quick start</h2>
				<p>
					Bell Tower is a Django app. It needs Python and nothing else to try: it keeps its data in
					one file until you point it at a database.
				</p>
				<div class="terminal">
					<div><span class="prompt">$</span> git clone https://github.com/Collert/belltower</div>
					<div><span class="prompt">$</span> cd belltower</div>
					<div><span class="prompt">$</span> pip install -r requirements.txt</div>
					<div><span class="prompt">$</span> python manage.py migrate</div>
					<div class="comment gap"># make the first admin, then start it</div>
					<div><span class="prompt">$</span> python manage.py createsuperuser</div>
					<div><span class="prompt">$</span> python manage.py runserver</div>
					<div class="comment gap">
						# in a second terminal: archiving and the nightly reset of daily checklists
					</div>
					<div><span class="prompt">$</span> python manage.py runscheduler</div>
				</div>
			</div>
			<div class="card early">
				<h3>What’s in the box</h3>
				<ul>
					<li>Projects, lists, sections, tasks, subtasks and comments</li>
					<li>My tasks, by project or by date, on a computer or a phone</li>
					<li>Pagers, the jingle editor and quiet hours</li>
					<li>Connected apps, the REST API and MCP</li>
					<li>Sign-in with a password, or with your own single sign-on</li>
				</ul>
				<p>This is an early build. Not there yet:</p>
				<ul class="later">
					<li>A Docker image, like the other buildings have</li>
					<li>One village sign-in through the Gatehouse</li>
					<li>Reminder emails through Post Office</li>
					<li>Screens in languages other than English</li>
				</ul>
			</div>
		</div>
	</section>

	<footer>
		<p>Made for whoever is holding the clipboard.</p>
	</footer>
</div>

<style>
	.bt {
		--paper: #f1efeb;
		--field: #f6f4f0;
		--card: #fff;
		--bt-ink: #24242a;
		--ink-2: #3f3e45;
		--muted: #5f5e66;
		--faint: #9c9aa2;
		--line: #e6e4e0;
		--orange: #f26b1d;
		--orange-hi: #ff7e33;
		--orange-soft: #fde9dc;
		--orange-text: #b4480f;
		--peach: #f7a878;
		--shadow: 0 1px 2px rgba(36, 36, 42, 0.06), 0 8px 24px rgba(36, 36, 42, 0.06);
		--head: 'Manrope', var(--font-body);
		font-family: var(--font-body);
		color: var(--bt-ink);
		background: var(--paper);
	}
	.bt :where(h1, h2, h3, p, ul, figure) {
		margin: 0;
	}
	.bt :where(ul) {
		padding: 0;
		list-style: none;
	}
	.bt :where(h1, h2, h3) {
		font-family: var(--head);
		font-weight: 800;
		letter-spacing: -0.02em;
	}
	.bt :where(button, input) {
		font-family: inherit;
	}
	.bt :where(button, a, input):focus-visible {
		outline: 3px solid var(--orange);
		outline-offset: 2px;
	}
	.wrap {
		max-width: 1160px;
		margin: 0 auto;
		padding: 0 28px;
	}
	.sr {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip-path: inset(50%);
		white-space: nowrap;
	}
	h2 {
		font-size: 34px;
		line-height: 1.12;
	}
	.sub {
		margin-top: 8px;
		color: var(--muted);
		font-size: 16px;
	}
	.card {
		background: var(--card);
		border-radius: 26px;
		box-shadow: var(--shadow);
	}
	.eyebrow {
		font-size: 12px;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--muted);
	}

	/* Hero */
	.hero {
		position: relative;
		overflow: hidden;
	}
	.back {
		position: absolute;
		left: 28px;
		top: 32px;
		font-weight: 800;
		font-size: 14px;
		color: var(--orange-text);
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
	.name :global(svg) {
		flex: none;
		border-radius: 16px;
	}
	h1 {
		font-size: 52px;
		line-height: 1;
	}
	.kicker {
		margin-top: 6px;
		font-size: 14px;
		font-weight: 700;
		color: var(--orange-text);
	}
	.tagline {
		margin-top: 28px;
		font-family: var(--head);
		font-size: 40px;
		font-weight: 800;
		line-height: 1.1;
		letter-spacing: -0.02em;
	}
	.lede {
		margin-top: 18px;
		font-size: 17.5px;
		line-height: 1.65;
		color: var(--ink-2);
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
		background: var(--card);
		color: var(--ink-2);
		font-size: 13px;
		font-weight: 700;
	}
	.actions {
		margin-top: 28px;
		display: flex;
		flex-wrap: wrap;
		gap: 12px;
	}
	.go {
		display: inline-flex;
		align-items: center;
		height: 48px;
		padding: 0 22px;
		border-radius: 18px;
		background: var(--card);
		color: var(--bt-ink);
		font-weight: 700;
		font-size: 15px;
		text-decoration: none;
		box-shadow: var(--shadow);
	}
	.go:hover {
		background: var(--field);
		color: var(--bt-ink);
	}
	.go--orange {
		background: var(--orange);
		box-shadow: 0 6px 16px rgba(242, 107, 29, 0.35);
	}
	.go--orange:hover {
		background: var(--orange-hi);
	}

	.hero-art {
		position: relative;
		justify-self: center;
		width: 100%;
		max-width: 420px;
		padding-bottom: 132px;
	}
	.project {
		display: flex;
		flex-direction: column;
		gap: 6px;
		padding: 24px 24px 26px;
		transform: rotate(-2deg);
	}
	.project strong {
		font-family: var(--head);
		font-size: 30px;
		font-weight: 800;
		letter-spacing: -0.02em;
		line-height: 1.1;
	}
	.meta {
		font-size: 14px;
		color: var(--muted);
	}
	.bar {
		margin-top: 12px;
		height: 8px;
		border-radius: 4px;
		background: var(--paper);
		overflow: hidden;
	}
	.bar span {
		display: block;
		height: 100%;
		border-radius: 4px;
		background: var(--orange);
	}
	.count {
		font-size: 14px;
		font-weight: 700;
		color: var(--ink-2);
	}
	.lists {
		margin-top: 10px;
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 8px;
	}
	.lists span {
		display: flex;
		justify-content: space-between;
		gap: 8px;
		padding: 9px 12px;
		border-radius: 14px;
		background: var(--field);
		font-size: 13.5px;
		font-weight: 700;
	}
	.lists b {
		font-weight: 600;
		color: var(--muted);
	}

	/* The pager */
	.device {
		width: 100%;
		max-width: 300px;
		box-sizing: border-box;
		padding: 14px 14px 12px;
		border-radius: 22px;
		background: var(--bt-ink);
		box-shadow:
			0 1px 2px rgba(36, 36, 42, 0.08),
			0 14px 34px rgba(36, 36, 42, 0.35);
	}
	.device--hero {
		position: absolute;
		right: -14px;
		bottom: 0;
		width: 270px;
		transform: rotate(4deg);
	}
	.screen {
		min-height: 104px;
		box-sizing: border-box;
		padding: 10px 12px 12px;
		border-radius: 10px;
		background: #111114;
		color: #f1efeb;
		font-family: var(--font-mono);
		font-size: 12.5px;
		line-height: 1.7;
	}
	.screen-head {
		display: flex;
		justify-content: space-between;
		gap: 8px;
		color: var(--orange-hi);
		font-weight: 700;
	}
	.screen-row {
		display: flex;
		gap: 7px;
		min-width: 0;
	}
	.screen-row i {
		flex: none;
		font-style: normal;
		color: var(--orange);
	}
	.screen-row span {
		min-width: 0;
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
	}
	.keys {
		margin-top: 12px;
		display: flex;
		justify-content: center;
		gap: 10px;
	}
	.keys > * {
		width: 34px;
		height: 10px;
		padding: 0;
		border: 0;
		border-radius: 5px;
		background: #4a4950;
	}
	.keys .mid {
		background: var(--orange);
	}
	.keys button {
		cursor: pointer;
		/* A bigger target than the key itself. */
		position: relative;
	}
	.keys button::after {
		content: '';
		position: absolute;
		inset: -12px -6px;
	}
	.keys button:hover {
		background: var(--orange-hi);
	}
	.device.buzzing {
		animation: buzz 0.55s linear;
	}
	@keyframes buzz {
		0%,
		100% {
			transform: none;
		}
		10%,
		50%,
		90% {
			transform: translateX(-4px) rotate(-1.2deg);
		}
		30%,
		70% {
			transform: translateX(4px) rotate(1.2deg);
		}
	}

	/* Ring the bell: the app's dark rail, as a band */
	.try-band {
		position: relative;
		overflow: hidden;
		background: var(--bt-ink);
		color: #fff;
		padding: 64px 0 56px;
	}
	.blob {
		position: absolute;
		right: -160px;
		bottom: -220px;
		width: 560px;
		height: 560px;
		border-radius: 50%;
		background: var(--orange);
		opacity: 0.16;
	}
	.try-band .wrap {
		position: relative;
	}
	.band-head {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		gap: 6px 18px;
	}
	.band-head p {
		color: #c9c8cf;
		font-size: 16px;
	}
	.try {
		margin-top: 28px;
		display: grid;
		grid-template-columns: minmax(0, 1.2fr) minmax(0, 0.8fr);
		gap: 22px;
		align-items: start;
	}
	.list {
		padding: 22px;
		color: var(--bt-ink);
	}
	.list-head {
		display: flex;
		align-items: flex-end;
		justify-content: space-between;
		gap: 12px;
	}
	.list-head h3 {
		margin-top: 2px;
		font-size: 30px;
		line-height: 1.1;
	}
	.rows {
		margin-top: 14px;
		display: flex;
		flex-direction: column;
	}
	.rows li {
		display: flex;
		align-items: center;
		gap: 10px;
		min-height: 48px;
		border-top: 1px solid var(--line);
	}
	.tick {
		flex: none;
		display: flex;
		padding: 6px;
		margin-left: -6px;
		border: 0;
		border-radius: 50%;
		background: none;
		cursor: pointer;
	}
	.row-title {
		flex: 1;
		min-width: 0;
		font-size: 15.5px;
		font-weight: 600;
	}
	.done .row-title {
		color: var(--faint);
		text-decoration: line-through;
	}
	.due {
		flex: none;
		font-size: 13px;
		color: var(--muted);
		font-variant-numeric: tabular-nums;
	}
	.avatar {
		flex: none;
		width: 28px;
		height: 28px;
		border-radius: 50%;
		background: var(--bt-ink);
		color: var(--peach);
		display: flex;
		align-items: center;
		justify-content: center;
		font-size: 10.5px;
		font-weight: 700;
	}
	.adder {
		margin-top: 8px;
		display: flex;
		gap: 8px;
	}
	.adder input {
		flex: 1;
		min-width: 0;
		height: 48px;
		box-sizing: border-box;
		padding: 0 16px;
		border: 0;
		border-radius: 16px;
		background: var(--field);
		color: var(--bt-ink);
		font-size: 15px;
	}
	.adder input::placeholder {
		color: var(--muted);
	}
	.adder button {
		flex: none;
		height: 48px;
		padding: 0 20px;
		border: 0;
		border-radius: 16px;
		background: var(--orange);
		color: var(--bt-ink);
		font-size: 15px;
		font-weight: 700;
		cursor: pointer;
		box-shadow: 0 6px 16px rgba(242, 107, 29, 0.35);
	}
	.adder button:hover {
		background: var(--orange-hi);
	}
	.ideas {
		margin-top: 12px;
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 6px;
		font-size: 13px;
		color: var(--muted);
	}
	.ideas button {
		padding: 6px 12px;
		border: 0;
		border-radius: 999px;
		background: var(--orange-soft);
		color: var(--orange-text);
		font-size: 13px;
		font-weight: 700;
		cursor: pointer;
	}
	.ideas button:hover {
		background: #fbd9c4;
	}

	.counter {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 18px;
		padding: 22px;
		border-radius: 26px;
		background: rgba(255, 255, 255, 0.06);
	}
	.follows {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: center;
		gap: 6px;
		font-size: 14px;
		font-weight: 700;
		color: #c9c8cf;
	}
	.follows button,
	.pill {
		height: 36px;
		padding: 0 14px;
		border: 0;
		border-radius: 12px;
		background: rgba(255, 255, 255, 0.1);
		color: #fff;
		font-size: 14px;
		font-weight: 700;
		cursor: pointer;
	}
	.follows button:hover,
	.pill:hover {
		background: rgba(255, 255, 255, 0.18);
	}
	.follows button.on {
		background: #fff;
		color: var(--bt-ink);
	}
	.said {
		min-height: 3em;
		font-size: 14.5px;
		line-height: 1.5;
		text-align: center;
		color: #fff;
	}
	.controls {
		display: flex;
		align-items: center;
		gap: 12px;
		font-size: 13px;
		line-height: 1.45;
		color: #c9c8cf;
	}
	.pill {
		flex: none;
	}
	.pill[aria-pressed='true'] {
		background: var(--orange);
		color: var(--bt-ink);
	}
	.note {
		margin-top: 18px;
		font-size: 14px;
		color: #c9c8cf;
	}

	/* How a tower is stacked: each floor a little further in */
	.shape {
		padding: 72px 0;
	}
	.floors {
		margin-top: 28px;
		display: flex;
		flex-direction: column;
		gap: 12px;
	}
	.floors article {
		margin-left: calc(var(--i) * 6%);
		padding: 20px 24px 22px;
		border-radius: 26px;
		background: var(--card);
		box-shadow: var(--shadow);
		display: grid;
		grid-template-columns: 96px minmax(0, 0.7fr) minmax(0, 1.3fr);
		gap: 8px 20px;
		align-items: baseline;
	}
	.tag {
		justify-self: start;
		padding: 3px 10px;
		border-radius: 999px;
		background: var(--orange-soft);
		color: var(--orange-text);
		font-size: 12px;
		font-weight: 700;
	}
	.floors h3 {
		font-size: 21px;
		line-height: 1.2;
	}
	.floors p {
		font-size: 15px;
		line-height: 1.6;
		color: var(--ink-2);
	}

	/* Pagers and the jingle editor */
	.pagers {
		padding: 72px 0;
		background: var(--orange-soft);
	}
	.pagers-grid {
		display: grid;
		grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr);
		gap: 48px;
		align-items: center;
	}
	.pagers-text > p {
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
		border-left: 3px solid var(--orange-text);
		border-bottom: 3px solid var(--orange-text);
		transform: rotate(-45deg);
	}
	.editor {
		padding: 22px;
	}
	.editor-head {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 12px;
	}
	.editor-head h3 {
		font-size: 22px;
	}
	.play {
		display: inline-flex;
		align-items: center;
		gap: 8px;
		height: 40px;
		padding: 0 16px;
		border: 0;
		border-radius: 14px;
		background: var(--bt-ink);
		color: #fff;
		font-size: 14px;
		font-weight: 700;
		cursor: pointer;
	}
	.play:hover {
		background: var(--ink-2);
	}
	.presets {
		margin-top: 14px;
		display: flex;
		flex-wrap: wrap;
		gap: 6px;
	}
	.presets button {
		padding: 6px 12px;
		border: 0;
		border-radius: 999px;
		background: var(--paper);
		color: var(--ink-2);
		font-size: 13px;
		font-weight: 700;
		cursor: pointer;
	}
	.presets button:hover {
		background: var(--line);
	}
	.presets button.on {
		background: var(--bt-ink);
		color: #fff;
	}
	.grid {
		margin-top: 16px;
		display: grid;
		grid-template-columns: 26px repeat(16, minmax(0, 1fr));
		gap: 4px;
		align-items: center;
	}
	.note-name {
		font-size: 10.5px;
		font-weight: 700;
		color: var(--faint);
	}
	.cell {
		aspect-ratio: 1;
		min-width: 0;
		padding: 0;
		border: 0;
		border-radius: 5px;
		background: var(--paper);
		cursor: pointer;
	}
	.cell.beat {
		background: #e4e1db;
	}
	.cell:hover {
		background: var(--peach);
	}
	.cell.on {
		background: var(--orange);
	}
	.hint {
		margin-top: 14px;
		font-size: 13.5px;
		line-height: 1.5;
		color: var(--muted);
	}

	/* Screenshots */
	.screens {
		padding: 72px 0;
	}
	.screen-grid {
		margin-top: 30px;
		display: grid;
		grid-template-columns: repeat(3, minmax(0, 1fr));
		gap: 30px 24px;
	}
	.shot {
		padding: 6px;
		border-radius: 20px;
		background: var(--card);
		box-shadow: var(--shadow);
	}
	.shot img {
		display: block;
		width: 100%;
		height: auto;
		border-radius: 15px;
	}
	figcaption {
		margin-top: 14px;
		padding: 0 6px;
	}
	figcaption h3 {
		font-size: 19px;
	}
	figcaption p {
		margin-top: 4px;
		font-size: 15px;
		line-height: 1.55;
		color: var(--ink-2);
	}

	/* How it behaves */
	.habits {
		padding: 72px 0;
		background: #e9e6e0;
	}
	.habit-grid {
		margin-top: 28px;
		display: grid;
		grid-template-columns: repeat(3, minmax(0, 1fr));
		gap: 16px;
	}
	.habit-grid article {
		padding: 22px 22px 24px;
	}
	.habit-grid h3 {
		font-size: 20px;
		line-height: 1.2;
	}
	.habit-grid p {
		margin-top: 8px;
		font-size: 15px;
		line-height: 1.6;
		color: var(--ink-2);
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
		border-radius: 20px;
		background: var(--bt-ink);
		color: #ecebef;
		font-family: var(--font-mono);
		font-size: 13.5px;
		line-height: 1.9;
		overflow-x: auto;
		white-space: nowrap;
	}
	.prompt {
		color: var(--orange-hi);
		margin-right: 8px;
	}
	.comment {
		color: #a9a8af;
	}
	.comment.gap {
		margin-top: 10px;
	}
	.early {
		padding: 24px;
	}
	.early h3 {
		font-size: 20px;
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
		border-bottom: 3px solid var(--peach);
		transform: none;
	}

	footer {
		background: var(--bt-ink);
	}
	footer p {
		padding: 26px 28px 30px;
		text-align: center;
		font-family: var(--head);
		font-size: 17px;
		font-weight: 700;
		color: var(--peach);
	}

	@media (max-width: 980px) {
		.hero-inner,
		.try,
		.pagers-grid,
		.start-grid {
			grid-template-columns: minmax(0, 1fr);
		}
		.screen-grid,
		.habit-grid {
			grid-template-columns: repeat(2, minmax(0, 1fr));
		}
		.hero-inner {
			padding-top: 84px;
		}
		.floors article {
			grid-template-columns: minmax(0, 1fr);
			margin-left: calc(var(--i) * 3%);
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
			font-size: 32px;
		}
		.screen-grid,
		.habit-grid {
			grid-template-columns: minmax(0, 1fr);
		}
		.wrap,
		.hero-inner {
			padding-left: 18px;
			padding-right: 18px;
		}
		.back {
			left: 18px;
		}
		.device--hero {
			right: 0;
			width: 240px;
		}
		.list,
		.counter,
		.editor {
			padding: 16px;
		}
		.adder button {
			padding: 0 14px;
		}
		.grid {
			grid-template-columns: 22px repeat(16, minmax(0, 1fr));
			gap: 2px;
		}
		.controls {
			flex-direction: column;
			text-align: center;
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.device.buzzing {
			animation: none;
		}
	}
</style>
