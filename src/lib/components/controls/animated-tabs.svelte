<script lang="ts">
	import { Spring } from 'svelte/motion';
	import { onMount, tick } from 'svelte';
	import { Tabs, TabsList, TabsTrigger } from '$lib/components/ui/tabs/index.js';

	export interface Tab {
		id: string;
		title: string;
	}

	interface Props {
		tabs: Tab[];
		value?: string;
		onValueChange?: (tabId: string) => void;
		class?: string;
	}

	let { tabs, value = $bindable(), onValueChange, class: className = '' }: Props = $props();

	$effect(() => {
		if (value === undefined && tabs.length > 0) {
			value = tabs[0].id;
		}
	});

	let tabsListRef = $state<HTMLElement | null>(null);

	let tabTriggerRefs = $state<Record<string, HTMLElement | null>>(
		Object.fromEntries(tabs.map((tab) => [tab.id, null]))
	);

	let pillPosition = $state<Spring<{ x: number; width: number }>>();
	let pillInitialized = $state(false);
	let pillVisible = $state(false);

	const initializePill = async () => {
		await tick();

		if (!value) return;

		const activeTabElement = tabTriggerRefs[value];
		if (activeTabElement && tabsListRef) {
			const listRect = tabsListRef.getBoundingClientRect();
			const tabRect = activeTabElement.getBoundingClientRect();

			const x = tabRect.left - listRect.left;
			const width = tabRect.width;

			pillPosition = new Spring({ x, width }, { stiffness: 0.25, damping: 0.75 });
			pillInitialized = true;

			setTimeout(() => {
				pillVisible = true;
			}, 50);
		}
	};

	const updatePillPosition = async () => {
		await tick();

		if (!value || !pillPosition) return;

		const activeTabElement = tabTriggerRefs[value];
		if (activeTabElement && tabsListRef) {
			const listRect = tabsListRef.getBoundingClientRect();
			const tabRect = activeTabElement.getBoundingClientRect();

			const x = tabRect.left - listRect.left;
			const width = tabRect.width;

			pillPosition.set({ x, width });
		}
	};

	$effect(() => {
		if (typeof window !== 'undefined' && value && pillInitialized) {
			updatePillPosition();
		}
	});

	const handleValueChange = (newValue: string) => {
		onValueChange?.(newValue);
	};

	onMount(() => {
		initializePill();

		const handleResize = () => updatePillPosition();
		window.addEventListener('resize', handleResize);

		return () => {
			window.removeEventListener('resize', handleResize);
		};
	});
</script>

<Tabs bind:value onValueChange={handleValueChange} class="w-fit {className}">
	<TabsList
		bind:ref={tabsListRef}
		class="relative rounded-full bg-neutral-100 px-1 py-2 data-[orientation=horizontal]:h-auto dark:bg-neutral-800"
	>
		{#if pillInitialized && pillPosition}
			<div
				class="pointer-events-none absolute top-1 bottom-1 z-0 rounded-full bg-black transition-opacity duration-300 ease-out dark:bg-white"
				class:opacity-100={pillVisible}
				class:opacity-0={!pillVisible}
				style="left: {pillPosition.current.x}px; width: {pillPosition.current.width}px;"
			></div>
		{/if}

		{#each tabs as tab}
			<TabsTrigger
				bind:ref={tabTriggerRefs[tab.id]}
				value={tab.id}
				class="relative z-10 min-w-[3rem] cursor-pointer border-0 bg-transparent text-neutral-600 hover:bg-transparent hover:text-black focus:bg-transparent focus:outline-none focus-visible:border-transparent focus-visible:bg-transparent focus-visible:ring-transparent focus-visible:outline-transparent focus-visible:outline-none active:bg-transparent data-[state=active]:border-0 data-[state=active]:bg-transparent data-[state=active]:font-bold data-[state=active]:text-white data-[state=active]:shadow-none dark:text-neutral-300 hover:dark:text-white dark:data-[state=active]:bg-transparent dark:data-[state=active]:text-black"
			>
				{tab.title}
			</TabsTrigger>
		{/each}
	</TabsList>
</Tabs>
