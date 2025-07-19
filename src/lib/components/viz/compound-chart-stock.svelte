<script lang="ts">
	import { BarChart, Highlight, Spline } from 'layerchart';
	import * as Card from '$lib/components/ui/card/index.js';
	import * as Chart from '$lib/components/ui/chart/index.js';

	const chartConfig = {
		open: { label: 'Open', color: 'var(--color-viz-primary)' },
		close: { label: 'Close', color: 'var(--color-viz-secondary)' },
		high: { label: 'High', color: '' },
		low: { label: 'Low', color: '' },
		volume: { label: 'Volume', color: 'var(--color-brand-grey)' }
	} satisfies Chart.ChartConfig;

	interface Props {
		data: {
			appleTicker: any;
		};
	}

	let { data }: Props = $props();
</script>

<Card.Root>
	<Card.Header class="flex flex-col items-stretch space-y-0 border-b p-0 sm:flex-row">
		<div class="flex flex-1 flex-col justify-center gap-1 px-6 py-5 sm:py-6">
			<Card.Title>Bar Chart - Interactive</Card.Title>
			<Card.Description>Showing total visitors for the last 3 months</Card.Description>
		</div>
	</Card.Header>
	<Card.Content class="px-2 sm:p-6">
		<Chart.Container config={chartConfig} class="aspect-auto h-[400px] w-full">
			<div class="relative h-full w-full">
				<!-- First chart (bar), with different domain scale for volume -->
				<div class="absolute inset-4">
					<BarChart
						data={data.appleTicker}
						x="date"
						y="volume"
						yNice={4}
						axis={false}
						grid={false}
						padding={{ left: 16, bottom: 16 }}
						props={{
							bars: { radius: 1, class: 'stroke-none fill-brand-grey/50' }
						}}
					/>
				</div>

				<!-- Second chart (line), responsible for tooltip -->
				<div class="absolute inset-4">
					<BarChart
						data={data.appleTicker}
						x="date"
						y={['open', 'close']}
						yNice={4}
						yDomain={null}
						padding={{ left: 16, bottom: 16 }}
						props={{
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
						{#snippet marks()}
							<Spline y="open" class="stroke-viz-primary" />
							<Spline y="close" class="stroke-viz-secondary" />
						{/snippet}

						{#snippet belowMarks()}
							<Highlight area={{ class: 'fill-brand-grey/15' }} />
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
											key: 'open',
											label: 'Open',
											value: dataPoint.open,
											format: 'currency',
											indicator: 'line'
										},
										{
											key: 'close',
											label: 'Close',
											value: dataPoint.close,
											format: 'currency',
											indicator: 'line'
										},
										{
											key: 'high',
											label: 'High',
											value: dataPoint.high,
											format: 'currency',
											indicator: 'none'
										},
										{
											key: 'low',
											label: 'Low',
											value: dataPoint.low,
											format: 'currency',
											indicator: 'none'
										},
										{
											key: 'volume',
											label: 'Volume',
											value: dataPoint.volume,
											format: 'integer',
											indicator: 'dot'
										}
									]}

									<div class="grid min-w-[200px] grid-cols-2 gap-x-4 gap-y-1">
										{#each fields as field}
											<div class="flex items-center gap-2">
												{#if field.indicator === 'line'}
													<div
														class="h-full w-1 rounded-[2px]"
														style="background-color: {chartConfig[
															field.key as keyof typeof chartConfig
														].color}"
													></div>
												{:else if field.indicator === 'dot'}
													<div
														class="size-2.5 shrink-0 rounded-[2px] border"
														style="background-color: {chartConfig[
															field.key as keyof typeof chartConfig
														].color}"
													></div>
												{:else}
													<div class="hidden"></div>
												{/if}
												<span class="text-muted-foreground text-sm">
													{field.label}
												</span>
											</div>
											<div class="text-right">
												<span class="font-mono text-sm font-medium tabular-nums">
													{#if field.format === 'currency'}
														${(field.value || 0).toLocaleString('en-US', {
															minimumFractionDigits: 2,
															maximumFractionDigits: 2
														})}
													{:else if field.format === 'integer'}
														{field.value?.toLocaleString() || 'N/A'}
													{:else}
														{field.value || 'N/A'}
													{/if}
												</span>
											</div>
										{/each}
									</div>
								{/snippet}
							</Chart.Tooltip>
						{/snippet}
					</BarChart>
				</div>
			</div>
		</Chart.Container>
	</Card.Content>
	<Card.Footer>
		<div class="flex w-full items-start gap-2 text-sm">
			<div class="grid gap-2">
				<div class="flex items-center gap-2 leading-none font-medium">
					Trending up by 5.2% this month
				</div>
				<div class="text-muted-foreground flex items-center gap-2 leading-none">
					Showing total visitors for the last 6 months
				</div>
			</div>
		</div>
	</Card.Footer>
</Card.Root>

<style>
</style>
