# MP2 Reflection

## What worked
Pairing recursive boundary chunking (`TARGET_CHUNK_SIZE = 500`, `max_size = 800`, splitting on `\n\n`, `\n`, `. `, and ` `) with **hybrid retrieval (BM25 + dense `text-embedding-3-small` vectors fused via Reciprocal Rank Fusion with `rrf_k = 60` and `fetch_k = k`)** achieved **100% source-match accuracy (5/5)** across all runs at both `K_VALUE = 3` and `K_VALUE = 5`. Fusing exact keyword scoring (`BM25Okapi`) with semantic vector search reliably surfaced rare proper nouns (such as *Wilhelm Gottsreich Sigismond von Ormstein* and *Colonel Lysander Stark*), locking in **3/3 fact recall** on `q3` and `q4` in every run. Increasing `K_VALUE` from `3` to `5` consistently improved multi-hop recall on `q5_blue_carbuncle_goose_chain` from **2/6–3/6** (averaging **2.5/6**) up to a steady **4/6** across repeated runs, lifting total fact recall from **14.5/23 (63.0%)** at `k = 3` to **16/23 (69.6%)** at `k = 5`.

## What didn't work
Increasing `K_VALUE` from `3` to `5` did not improve fact recall on `q1_red_headed_league_assistant` (**2/5** in every run) or `q2_speckled_band_murder_weapon` (**4/6** in every run), and `q5` still missed 2 of the 6 chain-of-custody steps. Because `fetch_k = k` without over-fetching, dense and BM25 each pull only `k` candidates, and on `q1` the query phrasing (*"assistant working at Jabez Wilson's pawnshop"* and *"his real identity"*) overweights early chunks introducing *Vincent Spaulding* while under-ranking the later reveal section (*The Identity of the Assistant*) containing *John Clay's* criminal record and white trouser knees.

## What I'd change
Larger chunks with sliding overlap: Raising TARGET_CHUNK_SIZE from 500 to 1,000–1,200 characters (max_size = 1,500) and wiring CHUNK_OVERLAP = 150–200 into chunk_recursive so multi-paragraph explanations stay together instead of breaking mid-scene.
Section-aware chunking with contextual headers: Adding heuristic section-header detection so section captures real story subheadings instead of repeating title, and prepending 
multi-query retrieval: Splitting multi-part questions into focused sub-queries
Metadata filtering on story titles: Filtering Qdrant by title when a question explicitly names a story (like A Scandal in Bohemia in q3) to eliminate cross-story distractors.

## One surprise
Raising `K_VALUE` from `3` to `5` consistently introduced **two cross-story distractor citations instead of one without hurting answer accuracy or average latency** (~**2709 ms** across `k = 3` runs vs. ~**2772 ms** across `k = 5` runs). On `q3_scandal_in_bohemia_client`, `k = 3` cited 1 distractor (`01_red_headed_league.txt`) while `k = 5` cited 2 distractors (`03_blue_carbuncle.txt` and `01_red_headed_league.txt`) across both runs because shared framing terms like *"221B Baker Street"* pulled opening scenes from other stories into slots 4 and 5—yet `gpt-4o-mini` ignored the irrelevant context and still scored **3/3 facts**.
