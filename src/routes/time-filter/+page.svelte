<script lang="ts">
	import * as Chart from '$lib/components/ui/chart/index.js';
	import * as Card from '$lib/components/ui/card/index.js';
	import { scaleUtc } from 'd3-scale';
	import { LineChart, Spline } from 'layerchart';
	import ChartContainer from '$lib/components/ui/chart/chart-container.svelte';
	import { cubicInOut } from 'svelte/easing';
	import AnimatedTabs, { type Tab } from '$lib/components/controls/animated-tabs.svelte';
	import { cn } from '$lib/utils/cn.js';

	const { data } = $props();

	let timeRange = $state<TimePeriod>('3year');

	type TimePeriod = (typeof timePeriods)[number]['id'];

	const timePeriods = [
		{ id: '3year', title: '3Y' },
		{ id: 'year', title: '1Y' },
		{ id: 'quarter', title: '3M' }
	] as const satisfies Tab[];

	const filteredData = $derived(
		data.energy.filter((item: { date: Date }) => {
			const referenceDate = new Date('2025-07-01');
			let daysToSubtract = 90;

			const daysInSeconds = 1000 * 60 * 60 * 24;
			const today = new Date();

			if (timeRange === 'quarter') {
				const firstDayOfMonth = new Date(today.getFullYear(), today.getMonth() - 3, 1);
				daysToSubtract = Math.floor((today.getTime() - firstDayOfMonth.getTime()) / daysInSeconds);
			} else if (timeRange === 'year') {
				const firstDayOfMonth = new Date(today.getFullYear() - 1, 0, 1);
				daysToSubtract = Math.floor((today.getTime() - firstDayOfMonth.getTime()) / daysInSeconds);
			} else {
				const firstDayOfMonth = new Date(today.getFullYear() - 3, 0, 1);
				daysToSubtract = Math.floor((today.getTime() - firstDayOfMonth.getTime()) / daysInSeconds);
			}

			referenceDate.setDate(referenceDate.getDate() - daysToSubtract);
			return item.date >= referenceDate;
		})
	);

	const chartConfig = {
		gas7DayRollingAverage: {
			label: 'Gas 7-Day Rolling Avg',
			color: 'var(--color-chart-2)'
		},
		electricity7DayRollingAverage: {
			label: 'Electricity 7-Day Rolling Avg',
			color: 'var(--color-chart-4)'
		},
		gasMonthlyAverage: {
			label: 'Gas Monthly Avg',
			color: 'var(--color-chart-1)'
		},
		electricityMonthlyAverage: {
			label: 'Electricity Monthly Avg',
			color: 'var(--color-chart-3)'
		}
	} satisfies Chart.ChartConfig;
</script>

<Card.Root>
	<Card.Header class="flex items-center gap-2 space-y-0 border-b py-5 sm:flex-row">
		<div class="grid flex-1 gap-1 text-center sm:text-left">
			<Card.Title>System Average Price of gas and System Price of electricity</Card.Title>
			<Card.Description class="max-w-2xl">
				The System Average Price of gas increased by 5% in June 2025 compared with the previous
				month while the System Price of electricity remained broadly unchanged.
			</Card.Description>
		</div>
		<AnimatedTabs tabs={timePeriods} bind:value={timeRange} />
	</Card.Header>
	<Card.Content>
		<ChartContainer config={chartConfig} class={cn('aspect-auto h-[400px] w-full')}>
			<LineChart
				data={filteredData}
				padding={{ left: 50 }}
				x="date"
				xScale={scaleUtc()}
				series={[
					{
						key: 'gas7DayRollingAverage',
						...chartConfig.gas7DayRollingAverage
					},
					{
						key: 'gasMonthlyAverage',
						...chartConfig.gasMonthlyAverage
					},
					{
						key: 'electricity7DayRollingAverage',
						...chartConfig.electricity7DayRollingAverage
					},
					{
						key: 'electricityMonthlyAverage',
						...chartConfig.electricityMonthlyAverage
					}
				]}
				props={{
					xAxis: {
						ticks: timeRange === '3year' ? 4 : undefined,
						format: (v) => {
							switch (timeRange) {
								case '3year':
									return v.toLocaleDateString('en-US', { year: 'numeric' });
								case 'year':
									return v.toLocaleDateString('en-US', { month: 'short', year: '2-digit' });
								default:
									return v.toLocaleDateString('en-US', {
										month: 'short',
										day: 'numeric'
									});
							}
						}
					},
					yAxis: {
						tickLength: 30,
						label: 'pence per kWh',
						labelPlacement: 'start',
						labelProps: {
							class: 'text-xs text-red-500'
						},
						motion: {
							type: 'tween',
							duration: 500,
							easing: cubicInOut
						}
					}
				}}
			>
				{#snippet marks({ series })}
					{#each series as s, i (s.key)}
						<Spline
							y={s.key}
							style="stroke: {s.color};"
							class="data-[is-monthly-average=true]:stroke-[2.5]"
							data-is-monthly-average={s.key.includes('Monthly')}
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
						class="[&_>_>div]:grid [&_>_>div]:grid-cols-2 [&_>_>div]:gap-x-4 [&_>_>div]:gap-y-1"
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
	<Card.Footer class="pt-6">
		<div class="flex w-full items-start gap-2 text-sm">
			<div class="grid gap-4">
				<div class="text-muted-foreground flex items-center gap-2 leading-none">
					System Average Price (SAP) of gas and System Price of electricity, monthly average and
					seven-day rolling average, UK, 1 January 2022 to 13 July 2025, non-seasonally adjusted.
				</div>
				<div class="flex flex-col items-start gap-2 leading-none font-medium">
					<p>
						<span class="text-muted-foreground text-sm">Publication:</span>
						<a
							href="https://www.ons.gov.uk/economy/economicoutputandproductivity/output/bulletins/economicactivityandsocialchangeintheukrealtimeindicators/17july2025#energy"
							class="text-blue-500 hover:underline"
							target="_blank"
							rel="noopener noreferrer"
							>Office for National Statistics
						</a>
					</p>
					<p>
						<span class="text-muted-foreground text-sm">Data:</span>
						Elexon, National Gas Transmission
					</p>
				</div>
			</div>
		</div>
	</Card.Footer>
</Card.Root>
