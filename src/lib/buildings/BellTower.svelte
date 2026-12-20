<!--
  Bell Tower's page, drawn like the inside of the tower: slate walls under an
  orange roof, a bell on a beam, and a wooden floor between each section. The
  toy at the top is a list with a pager beside it; add a task and the pager
  buzzes. Further down, the jingle editor chooses what that buzz sounds like.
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

	// The bell in the hero: half its width on each row, top to bottom.
	const bellRows = [2, 3, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 10, 11, 12, 13];
	// Counts rings, so the bell swings again each time.
	let rung = $state(0);

	function ring() {
		rung += 1;
		play(jingles[0].steps);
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

<!-- A section's name, on a wooden sign hung from two nails. -->
{#snippet sign(id: string, text: string)}
	<div class="sign">
		<div class="nails" aria-hidden="true"><span></span><span></span></div>
		<h2 {id}>{text}</h2>
	</div>
{/snippet}

{#snippet plank()}
	<div class="plank" aria-hidden="true"></div>
{/snippet}

<!-- The pager's screen. -->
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
		<div class="eaves" aria-hidden="true"></div>
		{#if !embedded}
			<div class="hero-back">
				<a class="back" href="/"><span aria-hidden="true">←</span> Hamlet</a>
			</div>
		{/if}
		<div class="hero-inner">
			<div class="hero-text">
				<div class="name">
					{@render logo(56)}
					<div>
						<h1>Bell Tower</h1>
						<p class="kicker">A Hamlet building · early build</p>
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
					<a class="btn btn--orange" href="https://github.com/Collert/belltower">View on GitHub</a>
					<a class="btn" href="#bt-start">Quick start</a>
				</div>
			</div>

			<!-- The belfry: a bell on a beam, and today's list nailed to the post. -->
			<div class="prop">
				<div class="beam" aria-hidden="true"></div>
				{#key rung}
					<button
						type="button"
						class="bell"
						class:swing={rung > 0}
						aria-label="Ring the bell"
						onclick={ring}
					>
						<svg viewBox="0 0 32 31" width="224" height="217" shape-rendering="crispEdges">
							<rect x="15" y="0" width="2" height="7" fill="#5e4630" />
							<rect x="13" y="6" width="6" height="1" fill="#2c2430" />
							{#each bellRows as half, i (i)}
								<rect x={15 - half} y={7 + i} width={half * 2 + 2} height="1" fill="#2c2430" />
								<rect x={16 - half} y={7 + i} width={half * 2} height="1" fill="#ecb246" />
								<rect
									x={17 - half}
									y={7 + i}
									width={Math.max(1, half >> 2)}
									height="1"
									fill="#ffde8c"
								/>
								<rect
									x={16 + half - Math.max(1, half >> 1)}
									y={7 + i}
									width={Math.max(1, half >> 1)}
									height="1"
									fill="#be822c"
								/>
							{/each}
							<rect x="2" y="24" width="28" height="1" fill="#2c2430" />
							<rect x="3" y="23" width="26" height="1" fill="#f26b1d" />
							<rect x="13" y="25" width="6" height="5" fill="#2c2430" />
							<rect x="14" y="25" width="4" height="4" fill="#be822c" />
							<rect x="14" y="25" width="1" height="3" fill="#ecb246" />
						</svg>
					</button>
				{/key}
				<div class="sheet" aria-hidden="true">
					<span class="nail"></span>
					<span class="sheet-kicker">Varenyky Festival</span>
					<span class="sheet-title">Kitchen</span>
					<span class="sheet-row done"><i></i>Light the boilers</span>
					<span class="sheet-row done"><i></i>Boil the first 200</span>
					<span class="sheet-row"><i></i>Fry the onions</span>
					<span class="sheet-row"><i></i>Refill the sour cream</span>
					<span class="sheet-foot">2 of 7 done</span>
				</div>
			</div>
		</div>
	</header>

	{@render plank()}

	<section class="wall wall--cream" aria-labelledby="bt-try">
		<div class="wrap">
			{@render sign('bt-try', 'Ring the bell')}
			<p class="intro">
				Add a task to the kitchen’s list and the pager on the counter buzzes for it.
			</p>
			<div class="try">
				<div class="paper list">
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
									class:on={t.done}
									aria-pressed={t.done}
									aria-label={t.done ? `Mark “${t.title}” not done` : `Mark “${t.title}” done`}
									onclick={() => toggle(t.id)}
								></button>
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
						<button type="submit" class="btn btn--orange">Add task</button>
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
						<span>Plays “{jingleName}”. The orange button checks a task off.</span>
					</div>
				</div>
			</div>
			<p class="note">
				This is a toy with a made-up restaurant. A real pager is a small screen with a buzzer that
				asks Bell Tower for its tasks every half minute.
			</p>
		</div>
	</section>

	{@render plank()}

	<section class="wall wall--slate" aria-labelledby="bt-shape">
		<div class="wrap">
			{@render sign('bt-shape', 'The floors')}
			<p class="intro">Project, lists, sections, tasks. Use as many floors as the job needs.</p>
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

	{@render plank()}

	<section class="wall wall--cream" aria-labelledby="bt-pagers">
		<div class="wrap">
			{@render sign('bt-pagers', 'The ringer’s desk')}
			<div class="pagers-grid">
				<div class="pagers-text">
					<h3>A pager for the people with their hands full</h3>
					<p>
						Cooks and stage crews don’t check their phones. A pager is a small screen with a buzzer
						that sits where the work is. It shows the next few tasks and plays a short tune when a
						new one arrives.
					</p>
					<ul class="ticks">
						<li>Each pager follows a list, one section of a list, or one person’s tasks</li>
						<li>
							A sound for a new task, one for an overdue task, and a reminder before it is due
						</li>
						<li>Quiet hours, with or without an exception for overdue tasks</li>
						<li>Pair it by typing the six-digit code on its screen</li>
						<li>Built from an ESP32, a 1.9 inch screen and a buzzer</li>
					</ul>
				</div>
				<div class="paper editor">
					<div class="editor-head">
						<h3>Write its jingle</h3>
						<button type="button" class="btn btn--dark" onclick={() => play(steps)}>
							<svg
								viewBox="0 0 8 8"
								width="14"
								height="14"
								shape-rendering="crispEdges"
								aria-hidden="true"
							>
								<path d="M1 0h2v1h2v1h2v4H5v1H3v1H1z" fill="currentColor" />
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
						One note at a time: tapping a step replaces the note in that column. The pager above
						plays whatever you write here.
					</p>
				</div>
			</div>
		</div>
	</section>

	{@render plank()}

	<section class="wall wall--slate" aria-labelledby="bt-screens">
		<div class="wrap">
			{@render sign('bt-screens', 'The lookout')}
			<p class="intro">
				These screenshots show Bell Tower with a made-up restaurant running a street festival.
			</p>
			<div class="screen-grid">
				{#each screens as s (s.src)}
					<figure>
						<div class="frame">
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

	{@render plank()}

	<section class="wall wall--cream" aria-labelledby="bt-habits">
		<div class="wrap">
			{@render sign('bt-habits', 'House rules')}
			<p class="intro">The rules it keeps, so nobody has to remember them.</p>
			<div class="board">
				{#each habits as h (h.title)}
					<article>
						<span class="pin" aria-hidden="true"></span>
						<h3>{h.title}</h3>
						<p>{h.text}</p>
					</article>
				{/each}
			</div>
		</div>
	</section>

	{@render plank()}

	<section class="wall wall--wood" aria-labelledby="bt-start">
		<div class="wrap">
			{@render sign('bt-start', 'The ground floor')}
			<div class="start-grid">
				<div>
					<h3>Quick start</h3>
					<p>
						Bell Tower is a Django app. It needs Python and nothing else to try: it keeps its data
						in one file until you point it at a database.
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
				<div class="paper early">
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
			<p class="plaque">Made for whoever is holding the clipboard.</p>
		</div>
	</section>
</div>

<style>
	.bt {
		--bt-ink: #2c2430;
		--slate: #34323e;
		--slate-deep: #2b2a34;
		--orange: #f26b1d;
		--orange-hi: #ff8a42;
		--orange-deep: #b4480f;
		--cream: #fff6dc;
		--paper: #fffbea;
		--tan: #ebddb8;
		--wood: #7a5a3c;
		--wood-deep: #5e4630;
		--soft: #3b323d;
		--hard: 4px 4px 0 rgba(44, 36, 48, 0.4);
		font-family: var(--font-body);
		color: var(--bt-ink);
	}
	.bt :where(h1, h2, h3, p, ul, figure) {
		margin: 0;
	}
	.bt :where(ul) {
		padding: 0;
		list-style: none;
	}
	.bt :where(h1, h2, h3) {
		font-family: var(--font-pixel);
		font-weight: 600;
		line-height: 1.15;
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
		display: flex;
		flex-direction: column;
		gap: 16px;
	}
	.sr {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip-path: inset(50%);
		white-space: nowrap;
	}
	.btn--orange {
		background: var(--orange);
	}
	.btn--orange:hover {
		background: var(--orange-hi);
	}
	.paper {
		background: var(--paper);
		border: 3px solid var(--bt-ink);
		box-shadow: var(--hard);
	}
	.eyebrow {
		font-size: 12px;
		font-weight: 800;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: #5a4e5c;
	}

	/* Walls, and the planks between floors */
	.wall {
		padding: 30px 16px 40px;
	}
	.wall--cream {
		background: repeating-linear-gradient(90deg, #f2e4c8 0 22px, #ecdbbb 22px 24px);
	}
	.wall--slate {
		background: repeating-linear-gradient(90deg, var(--slate) 0 30px, var(--slate-deep) 30px 33px);
		color: var(--cream);
	}
	.wall--wood {
		background: repeating-linear-gradient(90deg, #5e4630 0 46px, #523c29 46px 49px);
		color: var(--cream);
	}
	.plank {
		height: 14px;
		background: repeating-linear-gradient(90deg, var(--wood) 0 46px, var(--wood-deep) 46px 49px);
		border-top: 3px solid var(--bt-ink);
		border-bottom: 3px solid var(--bt-ink);
	}
	.sign {
		align-self: flex-start;
		display: flex;
		flex-direction: column;
	}
	.nails {
		display: flex;
		justify-content: space-between;
		padding: 0 22px;
		height: 12px;
	}
	.nails span {
		width: 3px;
		background: var(--bt-ink);
	}
	.wall--slate .nails span,
	.wall--wood .nails span {
		background: #14121a;
	}
	.sign h2 {
		padding: 8px 16px 10px;
		background: var(--wood);
		color: var(--cream);
		border: 3px solid var(--bt-ink);
		box-shadow: var(--hard);
		font-size: 24px;
		font-weight: 700;
		line-height: 1.1;
	}
	.intro {
		font-size: 17px;
		font-weight: 600;
		line-height: 1.55;
		max-width: 62ch;
	}

	/* Hero: under the eaves, with the bell on its beam */
	.hero {
		position: relative;
		overflow: hidden;
		padding: 74px 16px 48px;
		background: repeating-linear-gradient(90deg, var(--slate) 0 30px, var(--slate-deep) 30px 33px);
		color: var(--cream);
	}
	/* Roof tiles hanging over the edge: one round tile under each stripe. */
	.eaves {
		position: absolute;
		left: 0;
		right: 0;
		top: 0;
		height: 44px;
		background:
			radial-gradient(circle at 50% 0, var(--orange) 0 15px, transparent 16px) 0 28px / 64px 16px
				repeat-x,
			radial-gradient(circle at 50% 0, #c8521a 0 15px, transparent 16px) 32px 28px / 64px 16px
				repeat-x,
			repeating-linear-gradient(90deg, var(--orange) 0 32px, #c8521a 32px 64px) 0 0 / 100% 28px
				no-repeat;
		filter: drop-shadow(0 4px 0 rgba(0, 0, 0, 0.35));
		pointer-events: none;
	}
	.hero-back {
		position: relative;
		z-index: 2;
		max-width: 1160px;
		margin: -6px auto 22px;
	}
	.back {
		min-height: 44px;
		box-sizing: border-box;
		padding: 8px 14px;
		background: var(--cream);
		color: var(--bt-ink);
		border: 3px solid var(--bt-ink);
		box-shadow: 3px 3px 0 rgba(0, 0, 0, 0.4);
		font-family: var(--font-pixel);
		font-size: 17px;
		font-weight: 600;
		text-decoration: none;
		display: inline-flex;
		align-items: center;
		gap: 8px;
	}
	.back:hover {
		color: var(--bt-ink);
		transform: translate(-1px, -1px);
	}
	.hero-inner {
		position: relative;
		z-index: 1;
		max-width: 1160px;
		margin: 0 auto;
		display: grid;
		grid-template-columns: minmax(0, 1.2fr) minmax(0, 0.8fr);
		gap: 40px;
		align-items: center;
	}
	.hero-text {
		display: flex;
		flex-direction: column;
		gap: 18px;
	}
	.name {
		display: flex;
		align-items: center;
		gap: 14px;
	}
	.name :global(svg) {
		flex: none;
		display: block;
	}
	h1 {
		font-size: 44px;
		font-weight: 700;
		line-height: 1;
	}
	.kicker {
		margin-top: 4px;
		font-size: 13px;
		font-weight: 800;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: #f7a878;
	}
	.tagline {
		font-family: var(--font-pixel);
		font-size: 26px;
		font-weight: 600;
		line-height: 1.25;
		color: #ff9a57;
	}
	.lede {
		font-size: 16.5px;
		line-height: 1.6;
		color: #e4e1ea;
		max-width: 58ch;
	}
	.chips {
		display: flex;
		flex-wrap: wrap;
		gap: 8px;
	}
	.chips li {
		padding: 5px 10px;
		background: #45424f;
		border: 3px solid #625e6e;
		font-family: var(--font-pixel);
		font-size: 15px;
		font-weight: 500;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: 10px;
		padding-top: 4px;
	}

	.prop {
		position: relative;
		justify-self: center;
		width: 100%;
		max-width: 440px;
		height: 400px;
	}
	.beam {
		position: absolute;
		left: 0;
		right: 0;
		top: 0;
		height: 18px;
		background: repeating-linear-gradient(90deg, var(--wood) 0 46px, var(--wood-deep) 46px 49px);
		border: 3px solid var(--bt-ink);
		box-shadow: 4px 4px 0 rgba(0, 0, 0, 0.3);
	}
	.bell {
		position: absolute;
		right: 6px;
		top: 21px;
		padding: 0;
		border: 0;
		background: none;
		cursor: pointer;
		transform-origin: 50% 0;
		filter: drop-shadow(6px 7px 0 rgba(0, 0, 0, 0.35));
	}
	.bell svg {
		display: block;
	}
	.bell.swing {
		animation: swing 1.6s steps(16) both;
	}
	@keyframes swing {
		0%,
		100% {
			transform: none;
		}
		12% {
			transform: rotate(13deg);
		}
		32% {
			transform: rotate(-11deg);
		}
		52% {
			transform: rotate(8deg);
		}
		72% {
			transform: rotate(-5deg);
		}
		88% {
			transform: rotate(2deg);
		}
	}
	.sheet {
		position: absolute;
		left: 4px;
		top: 62px;
		width: 214px;
		box-sizing: border-box;
		display: flex;
		flex-direction: column;
		gap: 7px;
		padding: 26px 16px 16px;
		background: var(--paper);
		color: var(--bt-ink);
		border: 3px solid var(--bt-ink);
		box-shadow: 7px 8px 0 rgba(0, 0, 0, 0.35);
		transform: rotate(-3deg);
	}
	.nail {
		position: absolute;
		left: 50%;
		top: 7px;
		width: 10px;
		height: 10px;
		margin-left: -5px;
		background: var(--orange);
		border: 3px solid var(--bt-ink);
	}
	.sheet-kicker {
		font-size: 11px;
		font-weight: 800;
		letter-spacing: 0.1em;
		text-transform: uppercase;
		color: var(--orange-deep);
	}
	.sheet-title {
		font-family: var(--font-pixel);
		font-size: 26px;
		font-weight: 700;
		line-height: 1;
	}
	.sheet-row {
		display: flex;
		align-items: center;
		gap: 9px;
		padding-top: 7px;
		border-top: 2px dashed #c9b88f;
		font-size: 13.5px;
		font-weight: 700;
	}
	.sheet-row i {
		flex: none;
		width: 12px;
		height: 12px;
		border: 3px solid var(--bt-ink);
		background: var(--paper);
	}
	.sheet-row.done {
		color: #8a7d76;
		text-decoration: line-through;
	}
	.sheet-row.done i {
		background: var(--orange);
	}
	.sheet-foot {
		padding-top: 7px;
		border-top: 2px dashed #c9b88f;
		font-size: 12px;
		font-weight: 700;
		color: #5a4e5c;
	}

	/* The list */
	.try {
		display: grid;
		grid-template-columns: minmax(0, 1.2fr) minmax(0, 0.8fr);
		gap: 22px;
		align-items: start;
	}
	.list {
		padding: 18px;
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
		font-weight: 700;
	}
	.count {
		font-size: 14px;
		font-weight: 800;
	}
	.rows {
		margin-top: 12px;
		display: flex;
		flex-direction: column;
	}
	.rows li {
		display: flex;
		align-items: center;
		gap: 12px;
		min-height: 46px;
		border-top: 2px dashed #c9b88f;
	}
	.tick {
		flex: none;
		position: relative;
		width: 22px;
		height: 22px;
		padding: 0;
		border: 3px solid var(--bt-ink);
		background: #fff;
		cursor: pointer;
	}
	/* A bigger target than the box itself. */
	.tick::after {
		content: '';
		position: absolute;
		inset: -12px;
	}
	.tick.on {
		background: var(--orange);
		box-shadow: inset 0 0 0 3px var(--paper);
	}
	.row-title {
		flex: 1;
		min-width: 0;
		font-size: 15.5px;
		font-weight: 700;
	}
	.done .row-title {
		color: #8a7d76;
		text-decoration: line-through;
	}
	.due {
		flex: none;
		font-family: var(--font-mono);
		font-size: 13px;
		color: #5a4e5c;
	}
	.avatar {
		flex: none;
		width: 26px;
		height: 26px;
		background: var(--bt-ink);
		color: #f7a878;
		display: flex;
		align-items: center;
		justify-content: center;
		font-size: 10.5px;
		font-weight: 800;
	}
	.adder {
		margin-top: 4px;
		padding-top: 12px;
		border-top: 2px dashed #c9b88f;
		display: flex;
		gap: 8px;
	}
	.adder input {
		flex: 1;
		min-width: 0;
		height: 44px;
		box-sizing: border-box;
		padding: 0 12px;
		border: 3px solid var(--bt-ink);
		border-radius: 0;
		background: #fff;
		color: var(--bt-ink);
		font-size: 15px;
		font-weight: 600;
	}
	.adder input::placeholder {
		color: #6f6470;
	}
	.adder button {
		flex: none;
	}
	.ideas {
		margin-top: 12px;
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 6px;
		font-size: 13px;
		font-weight: 700;
		color: #5a4e5c;
	}
	.ideas button,
	.presets button {
		padding: 4px 9px;
		border: 3px solid var(--bt-ink);
		background: var(--tan);
		color: var(--bt-ink);
		font-size: 13px;
		font-weight: 700;
		cursor: pointer;
	}
	.ideas button:hover,
	.presets button:hover {
		background: #f7c9a6;
	}

	/* The pager on its counter */
	.counter {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 16px;
		padding: 18px;
		background: repeating-linear-gradient(90deg, var(--slate) 0 30px, var(--slate-deep) 30px 33px);
		color: var(--cream);
		border: 3px solid var(--bt-ink);
		box-shadow: var(--hard);
	}
	.follows {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: center;
		gap: 6px;
		font-size: 14px;
		font-weight: 700;
	}
	.follows button,
	.pill {
		min-height: 34px;
		padding: 0 10px;
		border: 3px solid var(--bt-ink);
		background: #55515f;
		color: var(--cream);
		font-size: 14px;
		font-weight: 700;
		cursor: pointer;
	}
	.follows button:hover,
	.pill:hover {
		background: #676273;
	}
	.follows button.on {
		background: var(--cream);
		color: var(--bt-ink);
	}
	.device {
		width: 100%;
		max-width: 300px;
		box-sizing: border-box;
		padding: 12px 12px 10px;
		background: #1c1b22;
		border: 3px solid #0e0d12;
		box-shadow:
			inset 0 0 0 3px #45424f,
			6px 6px 0 rgba(0, 0, 0, 0.4);
	}
	.screen {
		min-height: 100px;
		box-sizing: border-box;
		padding: 8px 10px 10px;
		background: #0b0b0e;
		border: 3px solid #45424f;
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
		margin-top: 10px;
		display: flex;
		justify-content: center;
		gap: 10px;
	}
	.keys > * {
		width: 34px;
		height: 12px;
		box-sizing: border-box;
		padding: 0;
		border: 3px solid #0e0d12;
		background: #6a6676;
	}
	.keys .mid {
		position: relative;
		background: var(--orange);
		cursor: pointer;
	}
	.keys .mid::after {
		content: '';
		position: absolute;
		inset: -14px -8px;
	}
	.keys .mid:hover {
		background: var(--orange-hi);
	}
	.device.buzzing {
		animation: buzz 0.55s steps(10);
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
	.said {
		min-height: 3em;
		font-size: 14.5px;
		font-weight: 600;
		line-height: 1.5;
		text-align: center;
	}
	.controls {
		display: flex;
		align-items: center;
		gap: 12px;
		font-size: 13px;
		line-height: 1.45;
		color: #d5d0dc;
	}
	.pill {
		flex: none;
	}
	.pill[aria-pressed='true'] {
		background: var(--orange);
		color: var(--bt-ink);
	}
	.note {
		font-size: 14px;
		color: #5a4e5c;
	}

	/* The floors: each one a little further in, like stairs */
	.floors {
		display: flex;
		flex-direction: column;
		gap: 12px;
	}
	.floors article {
		margin-left: calc(var(--i) * 6%);
		padding: 14px 16px 16px;
		background: var(--paper);
		color: var(--bt-ink);
		border: 3px solid var(--bt-ink);
		box-shadow: 4px 4px 0 rgba(0, 0, 0, 0.4);
		display: grid;
		grid-template-columns: 96px minmax(0, 0.7fr) minmax(0, 1.3fr);
		gap: 8px 18px;
		align-items: baseline;
	}
	.tag {
		justify-self: start;
		padding: 2px 8px;
		background: var(--orange);
		border: 3px solid var(--bt-ink);
		font-family: var(--font-pixel);
		font-size: 15px;
		font-weight: 600;
	}
	.floors h3 {
		font-size: 21px;
	}
	.floors p {
		font-size: 15px;
		line-height: 1.55;
		color: var(--soft);
	}

	/* Pagers and the jingle editor */
	.pagers-grid {
		display: grid;
		grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr);
		gap: 36px;
		align-items: start;
	}
	.pagers-text h3 {
		font-size: 26px;
	}
	.pagers-text > p {
		margin-top: 12px;
		font-size: 16.5px;
		line-height: 1.6;
		max-width: 34em;
	}
	.ticks {
		margin-top: 16px;
		display: flex;
		flex-direction: column;
		gap: 9px;
	}
	.ticks li,
	.early li {
		position: relative;
		padding-left: 28px;
		font-size: 15px;
		line-height: 1.45;
	}
	.ticks li::before,
	.early li::before {
		content: '';
		position: absolute;
		left: 0;
		top: 0.15em;
		width: 10px;
		height: 10px;
		border: 3px solid var(--bt-ink);
		background: var(--orange);
	}
	.editor {
		padding: 18px;
	}
	.editor-head {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 12px;
	}
	.editor-head h3 {
		font-size: 24px;
	}
	.presets {
		margin-top: 12px;
		display: flex;
		flex-wrap: wrap;
		gap: 6px;
	}
	.presets button.on {
		background: var(--bt-ink);
		color: var(--cream);
	}
	.grid {
		margin-top: 14px;
		padding: 8px;
		background: var(--bt-ink);
		display: grid;
		grid-template-columns: 26px repeat(16, minmax(0, 1fr));
		gap: 3px;
		align-items: center;
	}
	.note-name {
		font-family: var(--font-mono);
		font-size: 10.5px;
		font-weight: 700;
		color: #b9b3c2;
	}
	.cell {
		aspect-ratio: 1;
		min-width: 0;
		padding: 0;
		border: 0;
		border-radius: 0;
		background: #4a4654;
		cursor: pointer;
	}
	.cell.beat {
		background: #5d5969;
	}
	.cell:hover {
		background: #f7a878;
	}
	.cell.on {
		background: var(--orange);
		box-shadow: inset 0 0 0 2px #ffb27e;
	}
	.hint {
		margin-top: 12px;
		font-size: 13.5px;
		line-height: 1.5;
		color: #5a4e5c;
	}

	/* Screenshots, framed in wood */
	.screen-grid {
		padding-top: 6px;
		display: grid;
		grid-template-columns: repeat(3, minmax(0, 1fr));
		gap: 24px 18px;
	}
	figure {
		min-width: 0;
		display: flex;
		flex-direction: column;
		gap: 10px;
	}
	.frame {
		padding: 8px;
		background: var(--wood);
		border: 3px solid var(--bt-ink);
		box-shadow: 4px 4px 0 rgba(0, 0, 0, 0.4);
	}
	.frame img {
		display: block;
		width: 100%;
		height: auto;
		box-sizing: border-box;
		border: 3px solid var(--bt-ink);
		background: #f1efeb;
	}
	figcaption {
		padding: 8px 12px 10px;
		background: var(--tan);
		color: var(--bt-ink);
		border: 3px solid var(--bt-ink);
	}
	figcaption h3 {
		font-size: 19px;
	}
	figcaption p {
		margin-top: 2px;
		font-size: 14px;
		line-height: 1.45;
		color: var(--soft);
	}

	/* House rules, pinned to a cork board */
	.board {
		padding: 22px 18px;
		background: #c79a63;
		border: 3px solid var(--bt-ink);
		outline: 8px solid var(--wood);
		outline-offset: -11px;
		box-shadow: var(--hard);
		display: grid;
		grid-template-columns: repeat(3, minmax(0, 1fr));
		gap: 14px;
	}
	.board article {
		position: relative;
		padding: 20px 14px 14px;
		background: var(--paper);
		border: 3px solid var(--bt-ink);
		box-shadow: 3px 3px 0 rgba(44, 36, 48, 0.35);
	}
	.board article:nth-child(3n + 2) {
		background: #fde9dc;
	}
	.board article:nth-child(3n) {
		background: #fff1bd;
	}
	.pin {
		position: absolute;
		left: 50%;
		top: -6px;
		width: 8px;
		height: 8px;
		margin-left: -7px;
		background: var(--orange);
		border: 3px solid var(--bt-ink);
	}
	.board h3 {
		font-size: 19px;
	}
	.board p {
		margin-top: 6px;
		font-size: 14.5px;
		line-height: 1.5;
		color: var(--soft);
	}

	/* The ground floor */
	.start-grid {
		display: grid;
		grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
		gap: 28px;
		align-items: start;
	}
	.start-grid h3 {
		font-size: 22px;
	}
	.start-grid > div:first-child > p {
		margin-top: 8px;
		font-size: 15.5px;
		line-height: 1.6;
	}
	.terminal {
		margin-top: 14px;
		padding: 14px 16px;
		background: #1a141d;
		border: 3px solid var(--bt-ink);
		box-shadow: 4px 4px 0 rgba(0, 0, 0, 0.4);
		color: #ecebef;
		font-family: var(--font-mono);
		font-size: 13px;
		line-height: 1.9;
		overflow-x: auto;
		white-space: nowrap;
	}
	.prompt {
		color: var(--orange-hi);
		margin-right: 8px;
	}
	.comment {
		color: #a9a2b0;
	}
	.comment.gap {
		margin-top: 10px;
	}
	.early {
		padding: 18px;
		color: var(--bt-ink);
	}
	.early ul {
		margin-top: 12px;
		display: flex;
		flex-direction: column;
		gap: 9px;
	}
	.early p {
		margin-top: 18px;
		font-weight: 800;
	}
	.early .later li::before {
		background: var(--paper);
	}
	.plaque {
		align-self: center;
		margin-top: 14px;
		padding: 12px 20px;
		background: var(--orange);
		color: var(--bt-ink);
		border: 3px solid var(--bt-ink);
		box-shadow: 4px 4px 0 rgba(0, 0, 0, 0.4);
		font-family: var(--font-pixel);
		font-size: 18px;
		font-weight: 600;
		text-align: center;
	}

	@media (max-width: 900px) {
		.hero-inner,
		.try,
		.pagers-grid,
		.start-grid {
			grid-template-columns: minmax(0, 1fr);
		}
		.screen-grid,
		.board {
			grid-template-columns: repeat(2, minmax(0, 1fr));
		}
		.floors article {
			grid-template-columns: minmax(0, 1fr);
			margin-left: calc(var(--i) * 3%);
		}
	}
	@media (max-width: 620px) {
		h1 {
			font-size: 36px;
		}
		.tagline {
			font-size: 22px;
		}
		.screen-grid,
		.board {
			grid-template-columns: minmax(0, 1fr);
		}
		.prop {
			height: 360px;
		}
		.bell svg {
			width: 180px;
			height: auto;
		}
		.sheet {
			width: 190px;
		}
		.grid {
			grid-template-columns: 22px repeat(16, minmax(0, 1fr));
			gap: 2px;
			padding: 6px;
		}
		.controls {
			flex-direction: column;
			text-align: center;
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.device.buzzing,
		.bell.swing {
			animation: none;
		}
	}
</style>
