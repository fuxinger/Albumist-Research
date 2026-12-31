import Testing
@testable import AlbumistCore

@Test func exactlyNineOfTenPhotosCarryThePlaceDecisionOn() {
    let old = DecidedPlacesTests.place("Hessen", DecidedPlacesTests.photos(0..<10))
    let nine = DecidedPlacesTests.place("Fulda", DecidedPlacesTests.photos(0..<9))
    let eight = DecidedPlacesTests.place("Fulda", DecidedPlacesTests.photos(0..<8))

    #expect(DecidedPlacesTests.next(of: "Hessen", [[old], [nine]]) == ["Hessen": "Fulda"])
    #expect(DecidedPlacesTests.next(of: "Hessen", [[old], [eight]]).isEmpty)
}

@Test func photosAtHomeDoNotIncreaseTheCountryTripCount() {
    let fixtures = CountryPhotosTests()
    let realTrip = AlbumistID("visit")
    var home = fixtures.photo("home", "IT", "Rom", year: 2025, trip: AlbumistID("former-trip"))
    home.atHome = true
    let visitor = fixtures.photo("away", "IT", "Venedig", year: 2025, day: 2, trip: realTrip)
    let country = CountryPhotos.collect(countryCode: "IT", facts: [home, visitor], calendar: fixtures.utc)

    #expect(country.photoCount == 2)
    let assets: Set<AssetID> = ["home", "away"]
    #expect(country.assetIDs == assets)
    #expect(country.tripCount == 1)
}
