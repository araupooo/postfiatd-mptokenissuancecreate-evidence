# MPTokenIssuanceCreate — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation
below was taken from a local checkout of that commit with `grep -n` / direct reading; no other source was used for
line numbers.

Labels: [FAKTA] is source-proven, read directly from the pinned source with its citation. [ANALISIS] is modelled
inference about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a measured
value. Unproven / not-executed items are collected in section A7. The accompanying harness (`harness/model.py`) is
synthetic: it does not execute postfiatd, builds and links no upstream code, and observes no ledger. It mirrors
branch order only.

## A1. Format, feature gates, and flags

- [FAKTA] The transaction type is `ttMPTOKEN_ISSUANCE_CREATE`, numeric type 54, handled by class
  `MPTokenIssuanceCreate` (`include/xrpl/protocol/detail/transactions.macro:706`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable`
  (`include/xrpl/protocol/detail/transactions.macro:707`), gates it on `featureMPTokensV1`
  (`include/xrpl/protocol/detail/transactions.macro:708`), and assigns the `createMPTIssuance` privilege
  (`include/xrpl/protocol/detail/transactions.macro:709`).
- [FAKTA] The format lists exactly six transaction-specific fields, all `soeOPTIONAL`: `sfAssetScale`,
  `sfTransferFee`, `sfMaximumAmount`, `sfMPTokenMetadata`, `sfDomainID`, and `sfMutableFlags`
  (`include/xrpl/protocol/detail/transactions.macro:711-716`). There is no required transaction-specific field.
- [FAKTA] Field types: `sfAssetScale` UINT8 code 5 (`include/xrpl/protocol/detail/sfields.macro:40`),
  `sfTransferFee` UINT16 code 4 (`include/xrpl/protocol/detail/sfields.macro:53`), `sfMutableFlags` UINT32 code 53
  (`include/xrpl/protocol/detail/sfields.macro:120`), `sfMaximumAmount` UINT64 code 24
  (`include/xrpl/protocol/detail/sfields.macro:162`), `sfDomainID` UINT256 code 34
  (`include/xrpl/protocol/detail/sfields.macro:220`), and `sfMPTokenMetadata` VL code 30
  (`include/xrpl/protocol/detail/sfields.macro:319`).
- [FAKTA] `featureMPTokensV1` is declared `Supported::yes` with `VoteBehavior::DefaultNo`
  (`include/xrpl/protocol/detail/features.macro:64`); `featureDynamicMPT` is `Supported::no`
  (`include/xrpl/protocol/detail/features.macro:39`), `featureSingleAssetVault` is `Supported::yes`
  (`include/xrpl/protocol/detail/features.macro:52`), and `featurePermissionedDomains` is `Supported::yes`
  (`include/xrpl/protocol/detail/features.macro:59`), each `VoteBehavior::DefaultNo`.
- [FAKTA] Generic preflight looks up the transaction's feature and returns `temDISABLED` when that feature is not
  enabled (`src/xrpld/app/tx/detail/Transactor.h:416-420`), then returns `temDISABLED` when `checkExtraFeatures`
  returns false (`src/xrpld/app/tx/detail/Transactor.h:422-423`), before `preflight1` with the flag mask
  (`src/xrpld/app/tx/detail/Transactor.h:425-426`) and the transactor's own `preflight`
  (`src/xrpld/app/tx/detail/Transactor.h:428-429`).
- [FAKTA] `checkExtraFeatures` returns false when `sfDomainID` is present without both
  `featurePermissionedDomains` and `featureSingleAssetVault` enabled
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:31-34`), and when `sfMutableFlags` is present without
  `featureDynamicMPT` enabled (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:36-38`); otherwise it returns
  true (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:40`).
- [ANALISIS] Presence, not value, triggers both extra gates: a zero DomainID or zero MutableFlags still needs its
  feature(s) before the value checks in own preflight can reject it. Ordering is main gate, extra gates, flag mask,
  own preflight.
- [FAKTA] `getFlagsMask` returns `tfMPTokenIssuanceCreateMask`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:43-48`).
- [FAKTA] That mask is the complement of `tfUniversal | tfMPTCanLock | tfMPTRequireAuth | tfMPTCanEscrow |
  tfMPTCanTrade | tfMPTCanTransfer | tfMPTCanClawback` (`include/xrpl/protocol/TxFlags.h:154-155`), where the six
  MPT bits alias ledger flags `lsfMPTCanLock` through `lsfMPTCanClawback`
  (`include/xrpl/protocol/TxFlags.h:148-153`) with values `0x00000002` to `0x00000040`
  (`include/xrpl/protocol/LedgerFormats.h:184-189`), and `tfUniversal` is
  `tfFullyCanonicalSig | tfInnerBatchTxn` (`include/xrpl/protocol/TxFlags.h:60-62`).
- [FAKTA] A source comment states `tf/lsfMPTLocked` (`0x00000001`, `include/xrpl/protocol/LedgerFormats.h:183`) is
  intentionally omitted because this transaction is not allowed to modify it
  (`include/xrpl/protocol/TxFlags.h:145-147`).
- [ESTIMASI] Allowed flag bits evaluate to `0xC000007E`, so the create mask evaluates to `0x3FFFFF81`; flags
  `0x00000001` and `0x00000080` intersect the mask, while `0x00000000`, `0x0000007E`, and `0x80000000` do not.
- [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is nonzero
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`), and `preflight1` separately returns `temINVALID_FLAG` when
  `tfInnerBatchTxn` is set but `featureBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`).
- [FAKTA] The class uses the `Normal` consequences factory
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.h:47`) and declares `checkExtraFeatures`, `getFlagsMask`,
  `preflight`, `doApply`, and a static `create` helper
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.h:53-66`). It declares no `preclaim` override.
- [FAKTA] The ledger entry it creates is `ltMPTOKEN_ISSUANCE`, code `0x007e`
  (`include/xrpl/protocol/detail/ledger_entries.macro:407`), with required `sfIssuer`, `sfSequence`, `sfOwnerNode`,
  and `sfOutstandingAmount`, defaulted `sfTransferFee`, `sfAssetScale`, and `sfMutableFlags`, and optional
  `sfMaximumAmount`, `sfLockedAmount`, `sfMPTokenMetadata`, and `sfDomainID`
  (`include/xrpl/protocol/detail/ledger_entries.macro:408-420`).

## A2. Preflight (own)

- [FAKTA] Step 1, mutable flags: if `sfMutableFlags` is present and is either zero or intersects
  `tmfMPTokenIssuanceCreateMutableMask`, the result is `temINVALID_FLAG`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:55-57`).
- [FAKTA] The allowed mutable bits are the six mutate-capability bits aliasing `lsmfMPTCanMutateCanLock` through
  `lsmfMPTCanMutateCanClawback` plus metadata and transfer-fee bits
  (`include/xrpl/protocol/TxFlags.h:159-169`), with values `0x00000002`–`0x00000040`, `0x00010000`, and
  `0x00020000` (`include/xrpl/protocol/LedgerFormats.h:191-198`).
- [ESTIMASI] Allowed mutable bits evaluate to `0x0003007E`; `0x00000001` and `0x00000080` intersect the mutable
  mask, while `0x00010000` does not. Present-but-zero is rejected even though it intersects nothing.
- [FAKTA] Step 2, transfer fee: a present fee above `maxTransferFee` returns `temBAD_TRANSFER_FEE`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:59-62`), where `maxTransferFee` is 50000
  (`include/xrpl/protocol/Protocol.h:86`); a present nonzero fee without the `tfMPTCanTransfer` flag returns
  `temMALFORMED` (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:64-67`).
- [ANALISIS] The over-maximum check runs first, so fee 50001 without CanTransfer reports `temBAD_TRANSFER_FEE`, not
  `temMALFORMED`; fee 0 without CanTransfer passes, because only a nonzero fee is gated on the flag.
- [FAKTA] Step 3, domain: a present DomainID equal to zero returns `temMALFORMED`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:70-73`), and a present DomainID without `tfMPTRequireAuth`
  also returns `temMALFORMED` (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:75-77`).
- [FAKTA] Step 4, metadata: present metadata of length 0 or above `maxMPTokenMetadataLength` returns
  `temMALFORMED` (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:80-84`), where the maximum length is 1024
  (`include/xrpl/protocol/Protocol.h:254`).
- [FAKTA] Step 5, maximum amount: a present `sfMaximumAmount` of 0 returns `temMALFORMED`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:88-91`), and a value above `maxMPTokenAmount` returns
  `temMALFORMED` (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:93-94`), where `maxMPTokenAmount` is
  `0x7FFF'FFFF'FFFF'FFFF` (`include/xrpl/protocol/Protocol.h:257`).
- [ESTIMASI] Boundaries: fee 50000 passes with CanTransfer and 50001 fails; metadata lengths 1 and 1024 pass, 0 and
  1025 fail; MaximumAmount 1 and 2^63-1 pass, 0 and 2^63 fail.
- [FAKTA] Otherwise own preflight returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:96`). `sfAssetScale` is never read in preflight
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:51-97`).
- [ANALISIS] Any representable AssetScale value (the field is UINT8, section A1) therefore passes this stage
  unchecked; the harness models 0 and 255 both passing. Check order is mutable, fee, domain, metadata, maximum.

## A3. Preclaim

- [FAKTA] Before preclaim dispatch, generic code performs sequence, prior-transaction/last-ledger, signature, fee,
  and permission checks, returning early on any failure (`src/xrpld/app/tx/detail/applySteps.cpp:196-218`).
- [FAKTA] Dispatch then calls `T::preclaim(ctx)` (`src/xrpld/app/tx/detail/applySteps.cpp:221`). This transactor
  declares no override (section A1), so the base implementation applies, which returns `tesSUCCESS`
  unconditionally (`src/xrpld/app/tx/detail/Transactor.h:233-238`).
- [ANALISIS] There is no issuance-specific preclaim condition at all: existence, reserve, and directory capacity are
  decided only in apply. A generic preclaim failure masks every apply outcome below; the harness models it as a
  passthrough.

## A4. Apply: guards in create()

- [FAKTA] `doApply` forwards the account, transaction sequence value, transaction flags, and the six optional fields
  to the static `create` helper (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:164-179`), returning
  `tesSUCCESS` on a value and the helper's error otherwise
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:180`).
- [FAKTA] Guard 1: `create` peeks the account entry and returns `tecINTERNAL` when it is absent
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:105-107`), a line the source marks `LCOV_EXCL_LINE`.
- [FAKTA] Guard 2: when a prior balance is supplied and is below `accountReserve(ownerCount + 1)`, the result is
  `tecINSUFFICIENT_RESERVE` (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:109-112`).
- [ANALISIS] The comparison is strict (`<`), so a prior balance exactly equal to the reserve for one additional
  owned object passes; when no prior balance is supplied the reserve check is skipped entirely. The reserve amount
  itself depends on ledger fee settings and is modelled, not computed, in the harness.
- [FAKTA] The issuance ID is `makeMptID(sequence, account)`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:114`), which packs the big-endian sequence followed by the
  account bytes (`src/libxrpl/protocol/Indexes.cpp:172-179`), and the entry key is `keylet::mptIssuance(mptId)`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:115`), an `ltMPTOKEN_ISSUANCE` key hashed under the
  MPTOKEN_ISSUANCE namespace (`src/libxrpl/protocol/Indexes.cpp:539-545`).
- [FAKTA] Guard 3: the entry key is inserted into the owner's directory; a failed insertion returns `tecDIR_FULL`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:119-125`), also marked `LCOV_EXCL_LINE`.
- [ANALISIS] On either guard failure after the account peek, no entry has been inserted and the owner count has not
  changed; on `tecDIR_FULL` the directory insertion attempt is the only effect.

## A5. Apply: effects on success

- [FAKTA] The new entry's `sfFlags` is `args.flags & ~tfUniversal`, `sfIssuer` is the account,
  `sfOutstandingAmount` is 0, `sfOwnerNode` is the directory node, and `sfSequence` is the transaction sequence
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:127-132`).
- [ANALISIS] Universal flag bits accepted at preflight are therefore stripped before storage; only the six MPT bits
  can persist on the entry.
- [FAKTA] Each optional argument, when present, is copied to the matching entry field: MaximumAmount, AssetScale,
  TransferFee, MPTokenMetadata, DomainID, MutableFlags
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:134-150`); the entry is then inserted into the view
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:152`).
- [FAKTA] The owner count is adjusted by exactly `+1` after insertion
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:155-156`), and the helper returns the issuance ID
  (`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:158`).
- [ESTIMASI] An owner count of 0 becomes 1; an owner count of 5 becomes 6. The increment is exactly one regardless
  of which optional fields were supplied.
- [FAKTA] The `createMPTIssuance` privilege is `0x0040`, "the transaction can create a new MPT issuance"
  (`src/xrpld/app/tx/detail/InvariantCheck.cpp:81-82`), and the invariant check for that privilege requires exactly
  one issuance created and zero deleted (`src/xrpld/app/tx/detail/InvariantCheck.cpp:1525-1544`).
- [ANALISIS] Negative space: this transactor never deletes an entry, never creates a holder entry, never transfers
  value, and never sets a nonzero outstanding amount. Its complete success effect list is directory insertion, entry
  insertion with the fields above, and the owner-count increment.

## A6. Result codes and negative cases

- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`); `temMALFORMED` is -299
  (`include/xrpl/protocol/TER.h:87`); `temINVALID_FLAG` and `temDISABLED` are adjacent tem codes
  (`include/xrpl/protocol/TER.h:111-114`); `temBAD_TRANSFER_FEE` follows `temARRAY_TOO_LARGE`
  (`include/xrpl/protocol/TER.h:140-142`).
- [FAKTA] `tecDIR_FULL` is 121 (`include/xrpl/protocol/TER.h:287`), `tecINSUFFICIENT_RESERVE` is 141
  (`include/xrpl/protocol/TER.h:307`), and `tecINTERNAL` is 144 (`include/xrpl/protocol/TER.h:310`).
- [ANALISIS] Complete negative-case map, in the order the checks can first fire: `featureMPTokensV1` off
  (`temDISABLED`); DomainID without both domain/vault features, or MutableFlags without DynamicMPT (`temDISABLED`);
  any flag bit outside `0xC000007E`, or inner-batch bit without `featureBatch` (`temINVALID_FLAG`); mutable flags
  zero or outside `0x0003007E` (`temINVALID_FLAG`); fee above 50000 (`temBAD_TRANSFER_FEE`); nonzero fee without
  CanTransfer, zero DomainID, DomainID without RequireAuth, empty or over-1024 metadata, zero or over-2^63-1
  MaximumAmount (`temMALFORMED`); generic preclaim failure (passthrough); missing account entry (`tecINTERNAL`);
  prior balance below reserve for ownerCount+1 (`tecINSUFFICIENT_RESERVE`); directory insertion failure
  (`tecDIR_FULL`).
- [ANALISIS] Three distinct conditions share `temDISABLED` (main gate and two extra gates) and six share
  `temMALFORMED`; a caller seeing only the code cannot tell which condition fired, only the stage family.
- [FAKTA] The upstream test suite exercises the same headline paths: feature off gives `temDISABLED`, flag
  `0x00000001` gives `temINVALID_FLAG`, a nonzero fee without transfer gives `temMALFORMED`, DomainID with a needed
  feature off gives `temDISABLED`, fee above maximum gives `temBAD_TRANSFER_FEE`, and empty metadata, zero
  MaximumAmount, and over-range MaximumAmount give `temMALFORMED` (`src/test/app/MPToken_test.cpp:45-160`).

## A7. Limitations (unproven / not-executed)

- [ANALISIS] This report covers one transactor and the generic dispatch immediately around it. Fee claiming,
  sequence handling, signature validation, delegate permission contents, reserve computation from fee settings, and
  invariant enforcement beyond the cited privilege check are modelled only as ordering passthroughs, not analysed.
- [ANALISIS] The harness is a synthetic branch model: it does not execute postfiatd, does not serialize
  transactions, and observes no ledger, so it cannot evidence consensus, fee, or reserve behaviour. The reserve
  threshold is an input to the model, not a computed ledger value.
- [ANALISIS] Paths the source marks `LCOV_EXCL_LINE` (missing account entry, directory-full) are modelled from the
  code text; no claim is made that upstream tests reach them.
- [ANALISIS] Whether a duplicate issuance ID (same account and sequence) can reach `create`, and what directory
  insertion does then, is not established by the cited lines and is not modelled.
- [FAKTA] All citations are to the single pinned commit named at the top; behaviour at any other commit is out of
  scope.
