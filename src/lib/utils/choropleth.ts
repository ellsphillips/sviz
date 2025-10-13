import { extent } from 'd3-array';
import { scaleQuantile } from 'd3-scale';
import { schemeYlGnBu } from 'd3-scale-chromatic';

export interface BreakPoint {
	label: string;
	start: number;
	end: number;
}

export interface ChoroplethBreaksConfig {
	valueField?: string;
	numBreaks?: number;
	customLabels?: string[];
	labelFormatter?: (value: number, index: number) => string;
	colorScheme?: readonly string[];
}

export interface ChoroplethBreaksResult {
	breaks: BreakPoint[];
	colors: readonly string[];
	colorScale: ReturnType<typeof scaleQuantile<string, string>>;
}

type SeriesData = Record<string, unknown>;

export function computeBreakpointsWithColors(
	series: SeriesData[],
	config: ChoroplethBreaksConfig = {}
): ChoroplethBreaksResult {
	const {
		valueField = 'population',
		numBreaks = 5,
		customLabels,
		labelFormatter = (value: number) => value.toLocaleString(),
		colorScheme = schemeYlGnBu[Math.min(numBreaks, 9)] || schemeYlGnBu[9]
	} = config;

	const values = series
		.map((d) => {
			const val = d[valueField];
			return typeof val === 'number' ? val : Number(val);
		})
		.filter((v) => !isNaN(v));

	if (values.length === 0) {
		return {
			breaks: [],
			colors: [],
			colorScale: scaleQuantile<string, string>().domain([]).range([])
		};
	}

	const colorScale = scaleQuantile<string, string>()
		.domain(values)
		.range([...colorScheme]);

	const quantiles = colorScale.quantiles();
	const [min, max] = extent(values) as [number, number];

	if (min === undefined || max === undefined) {
		return { breaks: [], colors: [], colorScale };
	}

	const breakValues = [min, ...quantiles, max];

	const breaks = breakValues.slice(0, -1).map((start, i) => {
		const end = breakValues[i + 1];
		const label = customLabels?.[i] ?? labelFormatter(start, i);
		return { label, start, end };
	});

	return { breaks, colors: colorScheme, colorScale };
}

export function computeBreakpoints(
	series: SeriesData[],
	config: ChoroplethBreaksConfig = {}
): BreakPoint[] {
	return computeBreakpointsWithColors(series, config).breaks;
}

export function createQuantileColorScale(
	series: SeriesData[],
	valueField: string = 'population',
	colorRange: string[]
) {
	const values = series
		.map((d) => {
			const val = d[valueField];
			return typeof val === 'number' ? val : Number(val);
		})
		.filter((v) => !isNaN(v));

	return scaleQuantile<string, string>().domain(values).range(colorRange);
}
