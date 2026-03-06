% rebase('base.tpl', title=title)
<header class="header">
	<a href="{{url('group', group_id=group.id)}}"
	   class="icon-container header__group"
	   style="color: {{group.color}}"
	>
		<span class="icon icon-group"></span>
		{{group.name}}
	</a>
</header>

<main class="main">
	<!-- Show win message if the group won -->
	% if group.has_won():
	<div class="win-alert">
		<h2>Parabéns, o grupo {{group.name}} venceu todas as salas!</h2>
		<small>Corra para ser o primeiro a ganhar o prêmio.</small>
	</div>
	% end
	
	% if group_scores.count() == 0:
	<p>Grupo {{group.name}} ainda não venceu nenhuma sala.</p>
	% else:
	<!-- Show only the scores for the rooms that have nonzero score, otherwise they would know which rooms to go next -->
	<p>Pontuação:</p>
	<ul>
		% for group_score in group_scores:
		<li>{{group_score.room.name}}: {{group_score.score}}/{{desired_score_per_room}}</li>
		% end
	</ul>
	% end
</main>
