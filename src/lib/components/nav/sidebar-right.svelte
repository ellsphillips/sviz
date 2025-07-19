<script lang="ts">
	import Button from '$lib/components/ui/button/button.svelte';
	import * as Sidebar from '$lib/components/ui/sidebar/index.js';
	import Github from '@lucide/svelte/icons/github';
	import type { ComponentProps } from 'svelte';

	// This is sample data.
	const data = {
		user: {
			name: 'shadcn',
			email: 'm@example.com',
			avatar: '/avatars/shadcn.jpg'
		},
		calendars: [
			{
				name: 'My Calendars',
				items: ['Personal', 'Work', 'Family']
			},
			{
				name: 'Favorites',
				items: ['Holidays', 'Birthdays']
			},
			{
				name: 'Other',
				items: ['Travel', 'Reminders', 'Deadlines']
			}
		]
	};

	let { ref = $bindable(null), ...restProps }: ComponentProps<typeof Sidebar.Root> = $props();
</script>

<Sidebar.Root
	bind:ref
	collapsible="none"
	class="sticky top-0 hidden h-svh border-l p-4 lg:flex"
	{...restProps}
>
	<Sidebar.Header class="h-16">
		<span class="text-sm font-medium">On this page</span>
	</Sidebar.Header>
	<Sidebar.Content>
		<Sidebar.Menu>
			<Sidebar.MenuItem>
				<Sidebar.MenuButton>Installation</Sidebar.MenuButton>
			</Sidebar.MenuItem>
			<Sidebar.MenuItem>
				<Sidebar.MenuButton>Usage</Sidebar.MenuButton>
			</Sidebar.MenuItem>
		</Sidebar.Menu>
	</Sidebar.Content>
	<Sidebar.Footer class="flex items-end">
		<Button href="https://github.com/svizz/svizz" target="_blank" variant="ghost" size="icon">
			<Github class="h-4 w-4" />
		</Button>
	</Sidebar.Footer>
</Sidebar.Root>
