# LOOM Archive — Working Note on Spectral Tokenization

*Recovered  from the Meridian Archive, bundle M-3100-11, opened DE [recovery]. A  sheaf of eleven working leaves in three hands, undated, with the  Meridian station's inventory tag intact. The leaves are a working  document, not a formal paper; the recovery team has transcribed them as  such.*

---

## Recovery note

*The  bundle was recovered with the RCS-3100 folio and the lattice store, in  the same sealed archive. The leaves are a working document — numbered  notes, marginal corrections, a token table in a hand that is not the  main text's — and the recovery team has transcribed them without  regularization. Four leaves are substantially legible; three are  fragmentary; four are the team's conjectural reconstruction from  context.*

*The  material is outside the Department's usual scope, and the recovery team  flags this. The notes describe a communication scheme in which the  features of a spread-spectrum signal are themselves the semantic units —  not bits encoded in a spectrum, but the spectrum's structure as the  message. The scheme is not psychohistory. The team includes the notes  for three reasons: the fragment's author annotates them in her own hand;  the notes' §4 describes the physical layer of the Loom's provenance  chain, which the RCS-3100 folio's §3.5 assumes but does not specify; and  the notes' terminology recurs in the folio's marginalia, in a hand the  team has not identified. The notes are therefore archive material rather  than Department material, and the team presents them as such.*

*The  team's assessment is that the notes are a translation, a  reconstruction, or a development — the three are not distinguishable  from the surviving text. The terminology shifts mid-document in ways  that suggest layers, and the token table's fourth family is referenced  but never defined. The team has not been able to determine whether the  fourth family was lost or suppressed.*

---

## Working note: on the tokenization of spectral features

### §1. The distinction

The standard spread-spectrum scheme encodes *bits*  in a spectrum. The bits are the message, the spectrum is the carrier,  and the receiver's task is to despread and recover the bits. The scheme  described here does something else. The spectrum's *features*  — the chirp rate, the hop pattern, the notch position, the correlation  peak's shape — are themselves the message. The receiver does not  despread to bits; it *classifies* the features into tokens.

A  token is a feature, not a code for a feature. This is not a difference  of degree. It is a difference of kind, and the kind is the grammar.

### §2. Why

Three reasons, in order of our confidence.

**Graceful degradation.**  A bit-stream is either recovered or it is not; a partially-corrupted  bit-stream is a partially-wrong message, and the wrongness is not  localized. A spectral feature degrades continuously: a chirp whose rate  is corrupted by ten per cent is still classifiable as *a chirp of approximately that rate*,  and the classifier's confidence is a monotone function of the  corruption. The language is tolerant in a way bit-encoding is not, and  the tolerance is the point.

**Harmonic composition.** Tokens can be superposed. Two tokens transmitted simultaneously produce a compound spectrum whose features are the *interference*  of the components, and the compound is itself a token. The grammar is  the algebra of superpositions: the language is harmonic rather than  sequential, and its sentences are chords rather than strings. This is  the property that makes the language machine-native. A human listener  hears noise. A classifier hears a chord.

**Relay latency.**  The Bureau's relay network spans the galaxy, and the latency is  measured in hours to days. A sequential language requires the message's  order to be preserved. A harmonic language does not, because the chord's  meaning is a function of its components and not of their arrival order.  The language is order-free, and the order-freeness is what makes it  usable on a network where the order cannot be guaranteed.

*[Marginal  note, in the same hand, dated later: "The third reason is the Bureau's,  not ours. We should say so. The Bureau's relay network is not the only  place the language is used, and the other places are not the Bureau's."]*

### §3. The token table

*[The table is in a different hand from the main text. The team conjectures it is the second author's.]*

| Token             | Spectral feature                    | Classifier            | Notes                                             |
| ----------------- | ----------------------------------- | --------------------- | ------------------------------------------------- |
| Chirp-α           | Linear FM, rate α                   | Rate estimator        | The simplest token; the rate is the token's value |
| Hop-β             | Frequency-hop pattern, length β     | Sequence correlator   | The pattern is the token, not the bits            |
| Notch-γ           | Spectral notch at `fγ`              | Notch detector        | The notch's position is the token                 |
| Peak-δ            | Autocorrelation mainlobe, width δ   | Peak-shape classifier | The shape is the token; the width is its value    |
| Compound-ε        | Superposition of two or more tokens | Algebra of the above  | The grammar's unit; see §3.1                      |
| *[fourth family]* | *[illegible]*                       | *[illegible]*         | *[referenced in §4 and §5, never defined]*        |

#### §3.1. On composition

The compound token is not a concatenation. Two tokens superposed produce a spectrum whose features are the *sum* of the components' features, and the sum is not a token in the table; it is a *new* token, whose classification requires the classifier to have seen the components' compound before. The grammar is therefore *learned* rather than *defined*:  the set of admissible compounds is the set the classifier has been  trained on, and the language's sentences are the compounds the  classifier recognizes.

This  is the property that distinguishes the language from a code. A code's  grammar is its specification. A spectral language's grammar is its  training set, and the training set is not a document. The language is *unwritable* in the sense that a specification would be a specification of the classifier, not of the language.

### §4. The physical layer

*[This  section is the fragmentary one. The team has reconstructed it from the  surviving lines and from the RCS-3100 folio's §3.5.]*

The language's use in the provenance chain is at the *physical*  layer: the tokens are inscribed in the storage medium's spectral  response, and the chain's verification is the classifier's re-reading of  the tokens. A lattice store's "coherent regions" are the regions where  the tokens are still classifiable; its "incoherent regions" are the  regions where they are not. The chain's continuity across millennia is  therefore not the continuity of the bits; it is the continuity of the *tokens*, and the tokens' continuity is the classifier's, not the medium's.

This  is the reason the RCS-3100 folio's §3.5 does not specify the hash  function. The hash is not the chain's physical layer. The *tokens* are.

*[Marginal  note, in the fragment's author's hand: "This is what Halvern would not  accept. He wanted the chain to be bits. The chain is not bits. The chain  is the classifier's reading, and the classifier is a document we do not  have."]*

### §5. The open questions

Three, in order of urgency.

**The grammar's completeness.**  We do not know whether the token table is complete, or whether the  fourth family is the table's remainder. The classifier's training set  would answer the question, and the training set is not in the archive.

**The classifier's provenance.**  We do not know who trained the classifier, or on what corpus, or under  what standard. The language's grammar is the training set, and the  training set's provenance is the language's provenance. A language whose  grammar cannot be traced is a language whose sentences cannot be  verified.

**The fourth family.**  It is referenced in §4 and §5, and it is not in the table. We do not  know whether it was lost, suppressed, or never written down. The  fragment's author's marginalia refer to it as "the family the Bureau  would not register," which suggests suppression, but the margin's  context is lost.

*[The  note ends here. The remaining leaves are the team's conjectural  reconstruction, which the team has not included in this transcription.]*

---

## Closing recovery note

*The  notes are archive material, and the recovery team presents them without  the Department's authority. The team's assessment is that the notes are  evidence of a technology the Department used but did not own — the  Loom's provenance chain's physical layer is the Bureau's, not the  Department's, and the notes are the Department's attempt to understand a  layer it depended on but could not verify. The team notes that the  fragment's author's marginalia are the notes' most significant content:  her annotations are the only place in the archive where the Department's  dependence on the Bureau is stated in the Department's own words, and  the dependence is the reconstruction's central fact.*

*The  notes are held with the RCS-3100 folio, the lattice store, and the  fragment's author's manual. The four documents are the recovery team's  principal evidence. The evidence is not a proof. The team presents it as  evidence.*
