<script lang="ts">
	interface Props {
		building: 'town-hall' | 'pavilion' | 'switchboard' | 'post-office' | 'bell-tower';
		size?: number;
	}

	let { building, size = 56 }: Props = $props();
</script>

<svg viewBox="0 0 64 64" width={size} height={size} aria-hidden="true">
	{#if building === 'town-hall'}
		<rect width="64" height="64" rx="17" fill="#2b3a67" />
		<path
			d="M10.5 27L32 11.5L53.5 27Z"
			fill="#f6e9d2"
			stroke="#f6e9d2"
			stroke-width="3"
			stroke-linejoin="round"
		/>
		<rect x="15" y="27" width="34" height="25" rx="2.5" fill="#f6e9d2" />
		<circle cx="32" cy="27.5" r="7.2" fill="#2b3a67" />
		<path
			d="M32 23.6V27.5L34.8 29.4"
			fill="none"
			stroke="#f6e9d2"
			stroke-width="2"
			stroke-linecap="round"
			stroke-linejoin="round"
		/>
		<path d="M27.5 52V43.5A4.5 4.5 0 0 1 36.5 43.5V52Z" fill="#2b3a67" />
	{:else if building === 'switchboard'}
		<!-- Two jacks joined by a patch cord. -->
		<rect width="64" height="64" rx="17" fill="#ff4f8b" />
		<g fill="none" stroke="#1b1030" stroke-width="5.5" stroke-linecap="round">
			<circle cx="19" cy="19" r="6.5" />
			<circle cx="45" cy="45" r="6.5" />
			<path d="M24.500 23.500C35 26.500 29 41.500 39.500 44" />
		</g>
	{:else if building === 'bell-tower'}
		<!-- A tower with a bell in its arch. -->
		<rect width="64" height="64" rx="17" fill="#f26b1d" />
		<g fill="#24242a" transform="scale(0.5333)">
			<polygon points="28,46 60,16 92,46" />
			<path fill-rule="evenodd" d="M34 46 H86 V96 H34 Z M46 88 V64 A14 14 0 0 1 74 64 V88 Z" />
			<path d="M52 78 Q52 63 60 63 Q68 63 68 78 L71 81 H49 Z" />
			<circle cx="60" cy="85" r="2.5" />
			<rect x="26" y="94" width="68" height="9" rx="2" />
		</g>
	{:else if building === 'post-office'}
		<!-- A sealed envelope. -->
		<rect width="64" height="64" rx="17" fill="#0b7a85" />
		<rect x="10" y="16" width="44" height="31" rx="5" fill="#ffd2b5" />
		<path
			d="M12.5 19.5L32 34L51.5 19.5"
			fill="none"
			stroke="#0b7a85"
			stroke-width="3"
			stroke-linecap="round"
			stroke-linejoin="round"
		/>
		<circle cx="32" cy="34" r="7.5" fill="#0b7a85" />
		<path
			d="M32 30.2l1.2 2.5 2.7.4-2 1.9.5 2.7-2.4-1.3-2.4 1.3.5-2.7-2-1.9 2.7-.4z"
			fill="#ffd2b5"
		/>
	{:else}
		<rect width="64" height="64" rx="17" fill="#1f4a3a" />
		<circle cx="32" cy="19.5" r="3.2" fill="#f4a93b" />
		<path d="M12 42.5A20 18.5 0 0 1 52 42.5Z" fill="#f4a93b" />
		<path
			d="M19.5 37.5A13.5 12 0 0 1 26.5 29"
			fill="none"
			stroke="#1f4a3a"
			stroke-width="2.6"
			stroke-linecap="round"
		/>
		<path d="M9 47.5H55" stroke="#f4a93b" stroke-width="4.5" stroke-linecap="round" />
	{/if}
</svg>

<style>
	svg {
		flex: none;
		display: block;
	}
</style>
