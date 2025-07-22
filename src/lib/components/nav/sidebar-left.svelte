<script lang="ts">
	import ChartAreaIcon from '@lucide/svelte/icons/chart-area';
	import ChartBarIcon from '@lucide/svelte/icons/chart-bar';
	import ChartLineIcon from '@lucide/svelte/icons/chart-line';
	import NavComponents from '$lib/components/nav/nav-components.svelte';
	import NavMain from '$lib/components/nav/nav-main.svelte';
	import * as Sidebar from '$lib/components/ui/sidebar/index.js';
	import SvizLogo from '$lib/components/sviz-logo.svelte';
	import type { ComponentProps } from 'svelte';
	import NavSecondary from '$lib/components/nav/nav-secondary.svelte';

	const data = {
		navMain: [
			{
				title: 'Introduction',
				url: '/'
			},
			{
				title: 'Installation',
				url: '/installation'
			},
			{
				title: 'Dark mode',
				url: '/dark-mode'
			}
		],
		controls: [
			{
				title: 'Animated Tabs',
				url: '/animated-tabs'
			}
		],
		charts: {
			cartesian: [
				{
					title: 'Compound',
					url: '/compound'
				},
				{
					title: 'Time filter',
					url: '/time-filter'
				},
				{
					title: 'Timestep change',
					url: '/timestep-change'
				}
			],
			geo: [
				{
					title: 'Choropleth',
					url: '/choropleth'
				}
			]
		}
	};

	let { ref = $bindable(null), ...restProps }: ComponentProps<typeof Sidebar.Root> = $props();
</script>

<Sidebar.Root class="border-r-0" {...restProps}>
	<Sidebar.Header class="flex flex-col gap-8">
		<SvizLogo class="mr-auto h-16 w-auto p-2" />
		<NavMain items={data.navMain} />
	</Sidebar.Header>
	<Sidebar.Content>
		<NavSecondary title="Controls" items={data.controls} />
		{#each Object.entries(data.charts) as [title, items]}
			<NavSecondary {items} title={title.charAt(0).toUpperCase() + title.slice(1)} />
		{/each}
	</Sidebar.Content>
	<Sidebar.Rail />
</Sidebar.Root>
