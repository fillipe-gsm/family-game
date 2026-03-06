% rebase('base.tpl', title=title)
<!-- GET requests show a question, and POST checks the answer -->
<header class="header">
	<a href="{{url('group', group_id=group.id)}}"
	   class="icon-container header__group"
	   style="color: {{group.color}}"
	>
		<span class="icon icon-group"></span>
		{{group.name}}
	</a>
	<div class="icon-container">
		{{room.name}}
	</div>
	<div class="icon-container">
		<span class="icon icon-score"></span>
		{{group_room_score.score}}/{{desired_score_per_room}}
	</div>
</header>

<main class="main">
	% if answered_correctly:
	<div class="correct-answer">
		<h2 class="correct-answer__header">Resposta correta!</h2>
		<ul class="correct-answer__attempts">
			<li>Sua resposta: {{ answer_attempt }}</li>
			<li>Resposta esperada: {{ question.answer }}</li>
		</ul>
	</div>
	<a id="next-question"
	   href="{{url('room_group_next_question', room_uuid=room.uuid, group_id=group.id)}}"
	   class="button button--primary"
	>Próxima</a>
	% else:
	<form class="form"
	      action="{{url('room_group_question_check', room_uuid=room.uuid, group_id=group.id, question_uuid=question.uuid)}}"
	      method="post"
	>
		<fieldset class="form__fieldset">
			<label class="label question-title" for="answer">
				{{question.title}}
			</label>
			<input class="input--text {{'invalid' if is_invalid_answer else ''}}"
			       type="text"
			       id="answer"
			       name="answer"
			       value="{{answer_attempt}}"
			>
			% if is_invalid_answer:
			<small class="invalid-answer">Resposta incorreta</small>
			% end
			<input type="submit" class="input--submit" value="Enviar">
		</fieldset>
	</form>
	<a id="next-question"
	   href="{{url('room_group_next_question', room_uuid=room.uuid, group_id=group.id)}}"
	   class="button button--secondary"
	>Pular</a>
	<details class="hint">
		<summary class="hint__title">Dica</summary>
		<div class="hint__body">
			{{question.hint}}
		</div>
	</details>
	% end
</main>
