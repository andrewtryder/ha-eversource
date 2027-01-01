# Changelog

## [0.5.2](https://github.com/andrewtryder/ha-eversource/compare/v0.5.1...v0.5.2) (2027-01-01)


### Bug Fixes

* fail closed on out-of-window NH supply dates ([#115](https://github.com/andrewtryder/ha-eversource/issues/115)) ([e736c2a](https://github.com/andrewtryder/ha-eversource/commit/e736c2a622c9e002d06bbe386759db17811014b2))

## [0.5.1](https://github.com/andrewtryder/ha-eversource/compare/v0.5.0...v0.5.1) (2026-11-30)


### Bug Fixes

* secure Home Assistant test dependencies and maintain schema compatibility ([#99](https://github.com/andrewtryder/ha-eversource/issues/99)) ([8ce8c8e](https://github.com/andrewtryder/ha-eversource/commit/8ce8c8e96710ad3aa542675f4307188e42034044))

## [0.5.0](https://github.com/andrewtryder/ha-eversource/compare/v0.4.2...v0.5.0) (2026-11-13)


### Features

* show routine rate and outage checks in device activity ([#88](https://github.com/andrewtryder/ha-eversource/issues/88)) ([c0cb263](https://github.com/andrewtryder/ha-eversource/commit/c0cb26354272878db101d2e8154d3904ef22c75b))

## [0.4.2](https://github.com/andrewtryder/ha-eversource/compare/v0.4.1...v0.4.2) (2026-10-26)


### Bug Fixes

* clear session cookies to avoid sitefinity personalization failures ([#75](https://github.com/andrewtryder/ha-eversource/issues/75)) ([bcd399b](https://github.com/andrewtryder/ha-eversource/commit/bcd399baf3d9968084acd0337e09c518da64c667))

## [0.4.1](https://github.com/andrewtryder/ha-eversource/compare/v0.4.0...v0.4.1) (2026-10-22)


### Bug Fixes

* restore nh tariff html retrieval ([#68](https://github.com/andrewtryder/ha-eversource/issues/68)) ([0c01722](https://github.com/andrewtryder/ha-eversource/commit/0c017223618d1e0a6197d73d7cd4cc3050a360f0))

## [0.4.0](https://github.com/andrewtryder/ha-eversource/compare/v0.3.3...v0.4.0) (2026-10-01)


### Features

* **outages:** add municipality outage monitoring ([#52](https://github.com/andrewtryder/ha-eversource/issues/52)) ([0e6ff5b](https://github.com/andrewtryder/ha-eversource/commit/0e6ff5bf215648cc62d7879c79fc535ddf28b965))

## [0.3.3](https://github.com/andrewtryder/ha-eversource/compare/v0.3.2...v0.3.3) (2026-10-01)


### Bug Fixes

* improve tariff integration lifecycle and component discovery ([d8d2ac5](https://github.com/andrewtryder/ha-eversource/commit/d8d2ac512ccecdff22e4d1228cdbb5c034a0ee9e))

## [0.3.2](https://github.com/andrewtryder/ha-eversource/compare/v0.3.1...v0.3.2) (2026-10-01)


### Bug Fixes

* **deps:** use minimum version for beautifulsoup4 requirement ([#47](https://github.com/andrewtryder/ha-eversource/issues/47)) ([cfcdb32](https://github.com/andrewtryder/ha-eversource/commit/cfcdb32809e8340186c0b5e1c3531094c8c7e330))

## [0.3.1](https://github.com/andrewtryder/ha-eversource/compare/v0.3.0...v0.3.1) (2026-09-12)


### Bug Fixes

* evaluate tariff effective dates in eastern time and update documentation ([#37](https://github.com/andrewtryder/ha-eversource/issues/37)) ([e0c84cd](https://github.com/andrewtryder/ha-eversource/commit/e0c84cd1ddb7139a1328577e368f797f25e5d85e))

## [0.3.0](https://github.com/andrewtryder/ha-eversource/compare/v0.2.0...v0.3.0) (2026-09-05)


### Features

* add Connecticut Rate 1 tariffs ([#33](https://github.com/andrewtryder/ha-eversource/issues/33)) ([825ba6a](https://github.com/andrewtryder/ha-eversource/commit/825ba6a0d6eb2607d0f03fcd53e7aeded884a9dd))
* add Eastern Massachusetts R1 tariffs ([#36](https://github.com/andrewtryder/ha-eversource/issues/36)) ([7f795eb](https://github.com/andrewtryder/ha-eversource/commit/7f795eb09b89a369dc277547756734e2b19b2b23))
* add Western Massachusetts R1 tariffs ([#35](https://github.com/andrewtryder/ha-eversource/issues/35)) ([77cf779](https://github.com/andrewtryder/ha-eversource/commit/77cf7791bfb0af4d1dd504d44cb61a1ce4dd2888))

## [0.2.0](https://github.com/andrewtryder/ha-eversource/compare/v0.1.4...v0.2.0) (2026-09-05)


### Features

* add configurable tariff update interval ([#31](https://github.com/andrewtryder/ha-eversource/issues/31)) ([786e213](https://github.com/andrewtryder/ha-eversource/commit/786e213122fb55b3cb8f77d22ee180d9ea8e1cd6))

## [0.1.4](https://github.com/andrewtryder/ha-eversource/compare/v0.1.3...v0.1.4) (2026-09-05)


### Bug Fixes

* allow tariff tooling imports without Home Assistant ([#26](https://github.com/andrewtryder/ha-eversource/issues/26)) ([14dade3](https://github.com/andrewtryder/ha-eversource/commit/14dade3a3182a911a4cddfb6a31d2196081a97ab))

## [0.1.3](https://github.com/andrewtryder/ha-eversource/compare/v0.1.2...v0.1.3) (2026-09-05)


### Bug Fixes

* harden tariff tooling and rider lifecycle ([#18](https://github.com/andrewtryder/ha-eversource/issues/18)) ([348c2b9](https://github.com/andrewtryder/ha-eversource/commit/348c2b95e739c35a0a915bb1cbe11215b9f2379a))

## [0.1.2](https://github.com/andrewtryder/ha-eversource/compare/v0.1.1...v0.1.2) (2026-09-05)


### Bug Fixes

* align rate sensor metadata with ha conventions ([#9](https://github.com/andrewtryder/ha-eversource/issues/9)) ([be39d79](https://github.com/andrewtryder/ha-eversource/commit/be39d790fec9e8bf75aa98741469c053dfb1c18c))

## [0.1.1](https://github.com/andrewtryder/ha-eversource/compare/v0.1.0...v0.1.1) (2026-09-05)


### Bug Fixes

* prepare integration for additional territories ([d889b0f](https://github.com/andrewtryder/ha-eversource/commit/d889b0f654c005ce2d6ceedbd5ae9fbcac50aee6))
* use concrete integration runtime types ([#7](https://github.com/andrewtryder/ha-eversource/issues/7)) ([f82e77f](https://github.com/andrewtryder/ha-eversource/commit/f82e77fc800cca01da973412603479d6d6ae58d9))

## 0.1.0 (2026-09-05)


### Features

* add Eversource electricity rate integration ([f34532c](https://github.com/andrewtryder/ha-eversource/commit/f34532c6d1c8543917456695e68ca162ced31817))


### Bug Fixes

* add integration validation assets and tests ([9aa144b](https://github.com/andrewtryder/ha-eversource/commit/9aa144b6ca85359af81e1b3a26b97f6acc43323c))
* assign stable tariff entity ids ([d55df48](https://github.com/andrewtryder/ha-eversource/commit/d55df488f4e26580ea38395930f16e3cf067ab48))
* bootstrap initial release version ([5a9ed54](https://github.com/andrewtryder/ha-eversource/commit/5a9ed543f2c3e05dcc781090eacff4005965abd0))
* preserve documented tariff entity ids ([1e6328c](https://github.com/andrewtryder/ha-eversource/commit/1e6328cd68c647a4a712521790326930a740ab0b))
* sort integration manifest metadata ([f4f7146](https://github.com/andrewtryder/ha-eversource/commit/f4f71467410f198366695bf343c5e99d30a5c694))
* stabilize tariff sensor entity ids ([0b053e4](https://github.com/andrewtryder/ha-eversource/commit/0b053e4737862236bf485ea1bfec5c8284f848df))
* use stable tariff sensor object ids ([f7a9d05](https://github.com/andrewtryder/ha-eversource/commit/f7a9d05b5e472719848586e7da0327f7c3ea7f47))
