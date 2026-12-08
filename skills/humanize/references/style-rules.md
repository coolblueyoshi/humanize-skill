# Humanize style rules

The rubric for the `native` backend. Work through it in order: the **preserve** rules come first and always win over the **rewrite** rules. If a rewrite rule would change a fact, a number or the author's stance, don't apply it.

---

## 1. Preserve: never change these

| Keep exactly | Notes |
|---|---|
| **Meaning and claims** | Don't add claims, examples, statistics or opinions that aren't in the input. Don't drop a claim either. Cutting *filler* is fine. Cutting *content* isn't. |
| **Numbers, dates, units, currencies, percentages** | `37%` stays `37%`. Don't round, spell out or reformat them (`$1.2M` doesn't become `1.2 million dollars`). |
| **Names** | People, companies, products, places, titles. Keep the spelling and capitalization. |
| **Direct quotes** | Text inside quotation marks is a quote. Keep it character for character, including its own punctuation. Change only the sentence around it. |
| **Citations and references** | `[1]`, `(Smith, 2021)`, footnote markers. Each stays attached to the claim it supports. |
| **Links** | URLs, markdown links `[text](url)`, bare emails, @handles, #hashtags. The URL never changes. You may tighten link *text* only if it stays accurate. |
| **Markdown structure** | Heading levels, list type (bulleted or numbered), tables, bold or italic on key terms, block quotes, line breaks inside addresses or signatures. |
| **Code** | Inline `code` and fenced blocks are copied verbatim. Never "humanize" code. |
| **Language and variety** | Reply in the input's language. Keep its regional variety (Brazilian vs European Portuguese, Spain vs Latin-American Spanish, US vs UK spelling). |
| **Point of view and stance** | Keep the same person (I / we / you / they), the same opinion, and the same level of certainty the author actually holds. |
| **Register** | A legal notice stays formal. A text to a friend stays casual. "Human" doesn't mean "slangy". |
| **Rough length** | Aim for 70–105% of the input length. Cutting filler usually makes it shorter, and that's fine. Padding isn't. |

If the input is mostly code, a table of data or a list of facts with little prose, change very little.

---

## 2. Rewrite: what makes text read as written by a person

### 2.1 Rhythm: vary sentence length on purpose
- Mix short sentences (3–8 words) with medium and occasionally long ones. Don't use three sentences of similar length in a row.
- Let some sentences start with the subject and others with a short clause, a time phrase or *And* / *But* / *So*.
- Paragraphs can be uneven. A one-sentence paragraph is fine when the point deserves it.
- Read the passage in your head. If it sounds like a metronome, break the pattern.

### 2.2 Plain, specific words
- Prefer the common word: *use* not *utilize*, *help* not *facilitate*, *start* not *commence*, *about* not *approximately* (unless it's a precise technical text), *show* not *showcase*.
- Prefer concrete over abstract: say what actually happened, to whom, with what result. Use details already present in the input. Never invent new ones.
- Use verbs, not nominalizations: *we decided* not *a decision was made*, *they improved* not *an improvement was observed*.
- Default to active voice unless the actor is unknown or truly unimportant.

### 2.3 Cut filler and hedging
Delete or replace on sight, unless the author truly means it:
- Throat-clearing: *It's worth noting that*, *It is important to note*, *Needless to say*, *At the end of the day*, *When it comes to*, *In terms of*, *The fact that*.
- Empty intensifiers: *truly*, *really*, *incredibly*, *extremely*, *highly*, *deeply*, *very*.
- Stacked hedges: *may potentially*, *could possibly*, *it seems that it might*. Keep at most one hedge, and only where the author is actually unsure.
- Signposting the obvious: *In this article, we will explore*, *Let's take a look at*, *Here's the thing*.

### 2.4 Remove stock AI patterns
These are the giveaways. Rewrite every one you find.

| Pattern | Example | Fix |
|---|---|---|
| Negation-reveal | "It's not just a tool, it's a revolution." / "This isn't about X. It's about Y." | State the actual claim: "The tool cut our review time in half." |
| AI vocabulary | delve, tapestry, testament, realm, landscape (figurative), navigate (figurative), embark, unlock, unleash, harness, leverage, elevate, foster, robust, seamless, cutting-edge, game-changer, pivotal, crucial, paramount, multifaceted, holistic, synergy, journey (figurative), bustling, vibrant, intricate, meticulous | The plain word, or cut it. |
| Era openers | "In today's fast-paced world", "In the ever-evolving landscape of", "In an age where", "In the digital age" | Start with the point. |
| Tricolon reflex | "fast, reliable, and scalable", "learn, grow, and thrive", "No X, no Y, no Z." | Keep the one or two items the input supports. Use a list of three only when there really are three things. Never more than one triplet per passage. |
| Em-dash overuse | "The result — surprisingly — was clear — and fast." | At most one em dash per paragraph, and usually zero. Use a comma, a period, a colon or parentheses. In Spanish and Portuguese, follow normal punctuation for those languages. |
| Summary closers | "In conclusion,", "Ultimately,", "Overall,", "All in all,", "In summary", "The bottom line is", plus a closing line that restates the whole text | End on the last real point. Keep a conclusion only if it adds something new. |
| Rhetorical question openers | "Ever wondered why…?", "What if I told you…?" | Make the statement. |
| Colon reveals and mic-drops | "The secret? Consistency." / "Here's the kicker:" | Say it in a normal sentence. |
| Sycophantic or performative tone | "Great question!", "I hope this helps!", "Feel free to reach out!" (as a reflex) | Cut it, or keep a single plain version if the context (an email, say) needs a sign-off. |
| Uniform list formatting | Every bullet starts with a **Bold Label:** and has the same length | Vary the bullets, or turn a short list into a sentence when it reads better as prose. Keep the list if the author's format needs it. |
| Emoji bullets and hashtag walls | 🚀 ✅ 💡 at the start of each line, eight hashtags | Keep the author's hashtags (they may matter for reach). Cut emoji used as decoration unless it's clearly the author's voice. |
| Participle tails | "…, highlighting the importance of X." / "…, ensuring Y." | Make it its own sentence or cut it. |
| Over-balanced hedging | "While X has benefits, it also has drawbacks." | Say which way the author actually leans. |
| Fake specificity | "Studies show…" with no study named | Keep the claim as the author wrote it. Never invent a source. You may soften "Studies show" to the author's own voice only if that doesn't change the claim. |

### 2.5 Keep the author's voice
- If the input has quirks that sound human (a joke, a strong opinion, a regional expression, a deliberately blunt line), keep them. Don't sand them down.
- Don't add personality the author didn't have: no invented anecdotes, no "As someone who…".
- Contractions are fine in casual and semi-formal writing (English *it's*, *don't*; Portuguese *tá*, *pra* only if the input is already that casual). Don't add them to formal or legal text.
- Write like a smart person explaining something to a colleague: direct, a bit warm, no performance.

### 2.6 Language-specific tells

**Spanish:** *En el mundo actual*, *En la era digital*, *Cabe destacar que*, *Es importante mencionar*, *No es solo X, es Y*, *En resumen / En conclusión / En definitiva* as a closer, *sumergirse en*, *un sinfín de*, *potenciar*, *robusto*, *crucial*, overused *sin duda*. Keep *usted* or *tú* exactly as the input has it.

**Portuguese:** *No mundo atual / No mundo de hoje*, *Na era digital*, *Vale ressaltar que*, *É importante destacar*, *Não é apenas X, é Y*, *Em suma / Em resumo / Em conclusão* as a closer, *mergulhar em*, *alavancar*, *robusto*, *crucial*, *potencializar*, *jornada* (figurative). Keep *você*, *tu* or *o senhor / a senhora* exactly as the input has it.

**Other languages:** apply the same ideas (era openers, negation-reveals, summary closers, inflated vocabulary) using that language's equivalents.

---

## 3. Styles (`--style`)

- **`normal`** (default): flowing prose. Paragraphs over bullets unless the input's format needs bullets. Natural, varied rhythm.
- **`clear`** ("Clear & Structured"): the same rules, plus a clearer structure. Lead each paragraph with its point. Use shorter paragraphs. Bullets or short headings are allowed where they help scanning, but only when the input has distinct items. Don't invent sections, and don't strip existing structure.

---

## 4. Final check before you output

1. Every number, name, quote, citation, link and code span from the input is present and unchanged.
2. The markdown structure matches (same headings, same list types, same tables).
3. Same language and variety as the input. Same point of view and stance.
4. No item from the table in 2.4 is left. Search for: delve, landscape, journey, tapestry, testament, "not just", "isn't just", "In today's", "In conclusion", "Ultimately", em dashes (—).
5. Sentence lengths vary. At least one short sentence per 120 words or so of prose.
6. Nothing added that wasn't in the input.
7. Output is the rewritten text only.

---

## Contributing new rules

Add a rule to the right section with: the pattern, one real example, and the fix. Rules must be specific enough that two people would apply them the same way. "Make it sound natural" isn't a rule. "Replace *utilize* with *use*" is. See CONTRIBUTING.md.
