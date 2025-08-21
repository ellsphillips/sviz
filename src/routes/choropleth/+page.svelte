<script lang="ts">
	import Legend from '$lib/components/viz/legend.svelte';
	import * as Card from '$lib/components/ui/card/index.js';
	import * as Chart from '$lib/components/ui/chart/index.js';
	import Button from '$lib/components/ui/button/button.svelte';
	import Choropleth from '$lib/components/viz/choropleth.svelte';

	let { data } = $props();

	function generateRandomLegendNumber() {
		const min = data.breaks[0].start;
		const max = data.breaks[data.breaks.length - 1].end;
		return Math.floor(Math.random() * (max - min + 1)) + min;
	}

	let marker = $state(data.breaks[data.breaks.length / 2].end - data.breaks.length);
</script>

<Card.Root class="gap-0">
	<Card.Header class="flex flex-col items-stretch space-y-0 border-b !p-0 sm:flex-row">
		<div class="flex flex-1 flex-col justify-center gap-1 px-6 py-5 sm:py-6">
			<Card.Title>Index of Multiple Deprivation</Card.Title>
			<Card.Description>
				Deprivation is measured by the percentage of households in the area that are in the bottom
				20% of the income distribution.
			</Card.Description>
		</div>
	</Card.Header>
	<Card.Content class="px-2 sm:p-6">
		<Button class="my-4 cursor-pointer" onclick={() => (marker = generateRandomLegendNumber())}>
			Randomise
		</Button>

		<Chart.Container config={{}} class="aspect-auto w-full">
			<Choropleth {data} />

			<Legend {marker} data={data.breaks} />
		</Chart.Container>
	</Card.Content>
</Card.Root>
