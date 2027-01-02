/* Both local indexes pass lower-case, ё-normalized tokens here. Keep the
   surname ending: a pie («пирог») must not match the doctor («Пирогов»). */
function readerNameStem(word) {
  if (/^(?:лев|льв(?:а|у|ом|е))$/u.test(word)) return 'лев';
  if (/^ион(?:а|у|ы|е|ой|ою)$/u.test(word)) return 'иона';
  if (/^лукер(?:ья|ье|ью|ьи|ьей|ьею)$/u.test(word)) return 'лукерья';
  if (/^лошад(?:ь|и|ью|ей|ями|ям|ях|енк[ауие]|енкой|енок)$/u.test(word)) return 'лошадь';
  const family = /^(мерцалов|пирогов|алмазов|потапов|жилин|башмачкин|костылин|базаров|чичиков|онегин|чехов|пушкин|лермонтов|тургенев|крылов|лесков|некрасов|платонов|грибоедов|куприн|бунин|гаршин|распутин|фонвизин|солженицын|тютчев|медведев)(?:а|у|е|ой|ым|ыми|ы|ых|ою|ом|ами|ам|ах)?$/u.exec(word);
  if (family) return family[1];
  const adjective = /^(толст|великопольск|достоевск|паустовск)(?:ой|ий|ого|ому|ым|им|ом|ем|ая|ую|ей)$/u.exec(word);
  if (adjective) return adjective[1];
  const given = /^(антон|александр|михаил|иван|никола|алексе|андре|серге|федор|константин|денис|валентин|всеволод|самуил|[а-я]+ич|гогол|василис|дин)(?:а|у|е|ы|ом|ой|ою|й|я|ю|ем|ь)?$/u.exec(word);
  return given ? given[1] : null;
}
if (typeof module !== 'undefined') module.exports = readerNameStem;
