<script lang="ts">
	import Legend from '$lib/components/viz/legend.svelte';
	import * as Card from '$lib/components/ui/card/index.js';
	import * as Chart from '$lib/components/ui/chart/index.js';
	import Button from '$lib/components/ui/button/button.svelte';

	const data = [
		{
			label: 'Severely deprived',
			start: 15,
			end: 16
		},
		{
			label: 'Deprived',
			start: 16,
			end: 18.5
		},
		{
			label: 'Normal',
			start: 18.5,
			end: 25
		},
		{
			label: 'Moderately affluent',
			start: 25,
			end: 30
		},
		{
			label: 'Affluent',
			start: 30,
			end: 35
		},
		{
			label: 'Greatly affluent',
			start: 35,
			end: 40
		}
	];

	function generateRandomLegendNumber() {
		const min = data[0].start;
		const max = data[data.length - 1].end;
		return Math.floor(Math.random() * (max - min + 1)) + min;
	}

	let marker = $state(data[data.length / 2].end - data.length);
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
			<Legend {marker} {data} />
		</Chart.Container>
	</Card.Content>
</Card.Root>
