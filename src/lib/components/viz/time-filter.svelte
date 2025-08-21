<script lang="ts">
	import TrendingUpIcon from '@lucide/svelte/icons/trending-up';
	import * as Chart from '$lib/components/ui/chart/index.js';
	import * as Card from '$lib/components/ui/card/index.js';
	import { scaleUtc } from 'd3-scale';
	import { LineChart, Spline } from 'layerchart';
	import ChartContainer from '$lib/components/ui/chart/chart-container.svelte';
	import { cubicInOut } from 'svelte/easing';
	import AnimatedTabs, { type Tab } from '$lib/components/controls/animated-tabs.svelte';

	const { data } = $props();

	const timePeriods = [
		{ id: 'week', title: '1W' },
		{ id: 'month', title: '1M' },
		{ id: 'quarter', title: '3M' }
	] as const satisfies Tab[];

	type TimePeriod = (typeof timePeriods)[number]['id'];

	let timeRange = $state<TimePeriod>('week');

	const filteredData = $derived(
		data.filter((item: { date: Date }) => {
			const referenceDate = new Date(data[data.length - 1].date);
			let daysToSubtract = 90;
			if (timeRange === 'week') {
				daysToSubtract = 7;
			} else if (timeRange === 'month') {
				daysToSubtract = 30;
			} else if (timeRange === 'quarter') {
				daysToSubtract = 90;
			}

			referenceDate.setDate(referenceDate.getDate() - daysToSubtract);
			return item.date >= referenceDate;
		})
	);

	const chartConfig = {
		desktop: { label: 'Desktop', color: 'var(--color-viz-primary)' },
		mobile: { label: 'Mobile', color: 'var(--color-viz-secondary)' }
	} satisfies Chart.ChartConfig;
</script>

<Card.Root>
	<Card.Header class="flex items-center gap-2 space-y-0 border-b py-5 sm:flex-row">
		<div class="grid flex-1 gap-1 text-center sm:text-left">
			<Card.Title>Area Chart - Interactive</Card.Title>
			<Card.Description>Showing total visitors for the last 3 months</Card.Description>
		</div>
		<AnimatedTabs tabs={timePeriods} bind:value={timeRange} />
	</Card.Header>
	<Card.Content>
		<ChartContainer config={chartConfig} class="aspect-auto h-[400px] w-full">
			<LineChart
				data={filteredData}
				x="date"
				xScale={scaleUtc()}
				series={[
					{
						key: 'mobile',
						label: 'Mobile',
						color: chartConfig.mobile.color
					},
					{
						key: 'desktop',
						label: 'Desktop',
						color: chartConfig.desktop.color
					}
				]}
				props={{
					xAxis: {
						ticks: timeRange === 'week' ? 7 : undefined,
						format: (v) => {
							return v.toLocaleDateString('en-US', {
								month: 'short',
								day: 'numeric'
							});
						},
						motion: {
							type: 'tween',
							duration: 500,
							easing: cubicInOut
						}
					},

					yAxis: { format: () => '' }
				}}
			>
				{#snippet marks({ series })}
					{#each series as s, i (s.key)}
						<Spline
							y={s.key}
							style="stroke: {s.color};"
							motion={{
								type: 'tween',
								duration: 500,
								easing: cubicInOut
							}}
						/>
					{/each}
				{/snippet}
				{#snippet tooltip()}
					<Chart.Tooltip
						labelFormatter={(v: Date) => {
							return v.toLocaleDateString('en-US', {
								month: 'long'
							});
						}}
						indicator="line"
					/>
				{/snippet}
			</LineChart>
		</ChartContainer>
	</Card.Content>
	<Card.Footer>
		<div class="flex w-full items-start gap-2 text-sm">
			<div class="grid gap-2">
				<div class="flex items-center gap-2 leading-none font-medium">
					Trending up by 5.2% this month <TrendingUpIcon class="size-4" />
				</div>
				<div class="text-muted-foreground flex items-center gap-2 leading-none">
					January - June 2024
				</div>
			</div>
		</div>
	</Card.Footer>
</Card.Root>
