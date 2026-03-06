% rebase('base.tpl', title=title)
<main class="main">
	% if no_groups:
	<p>Nenhum grupo disponível.</p>
	% else:
	<p class="title">
		Escolha seu grupo:
	</p>
	<div class="groups">
		<!-- The colors will be given in inline style because the colors come from the database -->
		% for group in groups:
		<a id="group-link-{{group.id}}"
		   class="groups__link"
		   style="background-color: {{group.color}}"
		   href="{{url('room_group_next_question', room_uuid=room.uuid, group_id=group.id)}}"
		>{{group.name}}</a>
		% end
	</div>
	% end
</main>
