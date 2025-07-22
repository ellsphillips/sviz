<script lang="ts">
	import { BarChart, Highlight, LineChart } from 'layerchart';
	import * as Card from '$lib/components/ui/card/index.js';
	import * as Chart from '$lib/components/ui/chart/index.js';
	import { scaleThreshold, scaleTime } from 'd3-scale';
	import { Tween } from 'svelte/motion';
	import { cubicOut } from 'svelte/easing';

	type TooltipItem = {
		key: string;
		label: string;
		value: number;
		format: 'currency' | 'percentage' | 'integer';
		indicator: 'line' | 'dot';
	};

	let { data } = $props();

	const chartConfig = {
		value: { label: 'Value', color: 'var(--chart-2)' },
		change: { label: 'Change', color: 'var(--chart-5)' }
	} satisfies Chart.ChartConfig;

	const chartData = data.monthlyMetric.map((d: any, i: number) => ({
		...d,
		change:
			i > 0
				? ((d.value - data.monthlyMetric[i - 1].value) / data.monthlyMetric[i - 1].value) * 100
				: 0
	}));

	const changeValues = chartData.map((d: any) => d.change || 0);
	const changeMin = Math.min(...changeValues);
	const changeMax = Math.max(...changeValues);

	let hoveredDate = $state<Date | null>(null);
	let lineChartContext = $state<any>(null);
	let barChartContext = $state<any>(null);

	const animatedHighlightX = new Tween(0, { duration: 350, easing: cubicOut });

	$effect(() => {
		const tooltipData = lineChartContext?.tooltip?.data || barChartContext?.tooltip?.data;
		if (tooltipData?.date) {
			hoveredDate = new Date(tooltipData.date);
		} else {
			hoveredDate = null;
		}
	});

	const xScale = $derived(
		scaleTime()
			.domain([new Date(chartData[0].date), new Date(chartData[chartData.length - 1].date)])
			.range([0, lineChartContext?.width || barChartContext?.width || 100])
	);

	const hoveredChart = $derived(
		lineChartContext?.tooltip?.data ? 'line' : barChartContext?.tooltip?.data ? 'bar' : null
	);

	const highlightX = $derived(
		hoveredDate && (lineChartContext?.width || barChartContext?.width)
			? (() => {
					const x = xScale(hoveredDate);
					return isNaN(x) ? null : x;
				})()
			: null
	);

	$effect(() => {
		if (highlightX !== null) {
			animatedHighlightX.set(highlightX);
		}
	});

	$effect(() => {
		console.log('Hovered date updated:', hoveredDate);
		console.log('Hovered chart:', hoveredChart);
		console.log('Highlight X position:', highlightX);
	});
</script>

{#snippet tooltipItem(item: TooltipItem, value: number)}
	<div class="flex items-center gap-2">
		{#if item.indicator === 'line'}
			<div
				class="h-full w-1 rounded-[2px]"
				style="background-color: {chartConfig[item.key as keyof typeof chartConfig].color}"
			></div>
		{:else if item.indicator === 'dot'}
			<div
				class="size-2.5 shrink-0 rounded-[2px] border"
				style="background-color: {value > 0 ? 'var(--chart-5)' : 'var(--chart-3)'}"
			></div>
		{:else}
			<div class="hidden"></div>
		{/if}
		<span class="text-muted-foreground text-sm">
			{item.label}
		</span>
	</div>
	<div class="text-right">
		<span class="font-mono text-sm font-medium tabular-nums">
			{#if item.format === 'currency'}
				${(item.value || 0).toLocaleString('en-US', {
					minimumFractionDigits: 2,
					maximumFractionDigits: 2
				})}
			{:else if item.format === 'integer'}
				{item.value?.toLocaleString() || 'N/A'}
			{:else if item.format === 'percentage'}
				{(item.value || 0).toLocaleString('en-US', {
					style: 'percent',
					minimumFractionDigits: 2,
					maximumFractionDigits: 2
				})}
			{:else}
				{item.value || 'N/A'}
			{/if}
		</span>
	</div>
{/snippet}

<Card.Root>
	<Card.Header class="flex flex-col items-stretch space-y-0 border-b p-0 sm:flex-row">
		<div class="flex flex-1 flex-col justify-center gap-1 px-6 py-5 sm:py-6">
			<Card.Title>Bar Chart - Interactive</Card.Title>
			<Card.Description>Showing total visitors for the last 3 months</Card.Description>
		</div>
	</Card.Header>
	<Card.Content class="px-2 sm:p-6">
		<Chart.Container config={{}} class="flex aspect-auto h-[500px] w-full flex-col gap-4">
			<div class="h-[350px]" role="img" aria-label="Line chart showing value over time">
				<LineChart
					bind:context={lineChartContext}
					data={chartData}
					x="date"
					y="value"
					yDomain={null}
					series={[{ key: 'value', color: chartConfig.value.color }]}
					padding={{ left: 36, bottom: 40, right: 24 }}
					props={{
						yAxis: {
							label: 'Value',
							format: 'metric',
							ticks: 5
						},
						xAxis: {
							ticks: 10,
							rule: true,
							format: (v: Date) => {
								return v.toLocaleDateString('en-US', {
									month: 'short',
									day: 'numeric'
								});
							}
						},
						tooltip: { context: { mode: 'bisect-x' } }
					}}
				>
					{#snippet belowMarks()}
						<Highlight
							points={{ class: 'stroke-viz-primary stroke-1 fill-brand-grey/15' }}
							lines={{
								class: 'stroke-brand-grey/15 transition-opacity duration-200 ease-in-out'
							}}
						/>
						<line
							x1={animatedHighlightX.current}
							y1={0}
							x2={animatedHighlightX.current}
							y2="calc(100% - 40px)"
							class="stroke-brand-grey/50 transition-opacity duration-200 ease-in-out"
							class:opacity-100={hoveredChart !== 'line' && hoveredDate && highlightX !== null}
							class:opacity-0={!(hoveredChart !== 'line' && hoveredDate && highlightX !== null)}
							stroke-width="2"
						/>
					{/snippet}

					{#snippet tooltip()}
						<Chart.Tooltip
							labelFormatter={(v: Date) => {
								return v.toLocaleDateString('en-US', {
									month: 'short',
									day: 'numeric',
									year: 'numeric'
								});
							}}
						>
							{#snippet formatter({ item })}
								{@const dataPoint = item.payload}
								{@const fields = [
									{
										key: 'value',
										label: 'Value',
										value: dataPoint.value,
										format: 'currency',
										indicator: 'line'
									},
									{
										key: 'change',
										label: 'Change',
										value: dataPoint.change,
										format: 'percentage',
										indicator: 'dot'
									}
								]}

								<div class="grid min-w-[200px] grid-cols-2 gap-x-4 gap-y-1">
									{#each fields as field}
										{@render tooltipItem(field as TooltipItem, dataPoint.change)}
									{/each}
								</div>
							{/snippet}
						</Chart.Tooltip>
					{/snippet}
				</LineChart>
			</div>

			<div class="h-[150px]" role="img" aria-label="Bar chart showing percentage change over time">
				<BarChart
					bind:context={barChartContext}
					data={chartData}
					x="date"
					y="change"
					cScale={scaleThreshold()}
					cDomain={[0]}
					cRange={['var(--color-chart-5)', 'var(--color-chart-3)']}
					yNice
					yDomain={[changeMin - 5, changeMax + 5]}
					axis="y"
					padding={{ left: 36, bottom: 40, right: 24 }}
					props={{
						bars: { rounded: 'none', class: 'stroke-none' },
						yAxis: { grid: true, format: 'metric', ticks: 3, label: 'Change' },
						xAxis: {
							ticks: 10,
							rule: true,
							format: (v: Date) => {
								return v.toLocaleDateString('en-US', {
									month: 'short',
									day: 'numeric'
								});
							}
						},
						tooltip: { context: { mode: 'band' } }
					}}
				>
					{#snippet belowMarks()}
						<Highlight area={{ class: 'fill-muted/50' }} />
						<rect
							x={animatedHighlightX.current}
							y={0}
							width={6}
							height="calc(100% - 40px)"
							class="fill-muted/50 transition-opacity duration-200 ease-in-out"
							class:opacity-100={hoveredChart !== 'bar' && hoveredDate && highlightX !== null}
							class:opacity-0={!(hoveredChart !== 'bar' && hoveredDate && highlightX !== null)}
						/>
					{/snippet}

					{#snippet tooltip()}
						<Chart.Tooltip
							labelFormatter={(v: Date) => {
								return v.toLocaleDateString('en-US', {
									month: 'short',
									day: 'numeric',
									year: 'numeric'
								});
							}}
						>
							{#snippet formatter({ item })}
								{@const dataPoint = item.payload}
								{@const fields = [
									{
										key: 'value',
										label: 'Value',
										value: dataPoint.value,
										format: 'currency',
										indicator: 'line'
									},
									{
										key: 'change',
										label: 'Change',
										value: dataPoint.change,
										format: 'percentage',
										indicator: 'dot'
									}
								]}

								<div class="grid min-w-[200px] grid-cols-2 gap-x-4 gap-y-1">
									{#each fields as field}
										{@render tooltipItem(field as TooltipItem, dataPoint.change)}
									{/each}
								</div>
							{/snippet}
						</Chart.Tooltip>
					{/snippet}
				</BarChart>
			</div>
		</Chart.Container>
	</Card.Content>
</Card.Root>
