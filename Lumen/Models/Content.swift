import Foundation

/// A piece of copy in every supported language.
struct LText: Codable, Hashable {
    let en: String
    let es: String

    init(_ en: String, _ es: String) {
        self.en = en
        self.es = es
    }

    func callAsFunction(_ language: AppLanguage) -> String {
        language == .es ? es : en
    }

    /// Same as calling the value directly. Handy after optional chaining: `title?.t(lang)`.
    func t(_ language: AppLanguage) -> String { self(language) }

    /// Fills `%@` / `%d` placeholders.
    func f(_ language: AppLanguage, _ args: CVarArg...) -> String {
        String(format: self(language), arguments: args)
    }
}

struct VerseRef: Codable, Hashable {
    let book: String
    let chapter: Int
    let verseStart: Int
    let verseEnd: Int

    func display(_ language: AppLanguage) -> String {
        let name = BibleBooks.name(for: book, language)
        let verses = verseStart == verseEnd ? "\(verseStart)" : "\(verseStart)-\(verseEnd)"
        return "\(name) \(chapter):\(verses)"
    }
}

enum CardKind: String, Codable {
    case verse, choice
    /// Study cards: read-only, no answer needed.
    case crossRef, wordStudy, papal
    /// Memorization drills. Still decodable, no longer used by the seeded content.
    case missingWord, order
}

/// Another passage that sheds light on the one being read.
struct CrossLink: Codable, Hashable {
    let ref: VerseRef
    /// Scripture text keyed by translation id, pulled from the same public-domain sources.
    let text: [String: String]
    /// Why this passage belongs next to today's reading.
    let note: LText

    func verseText(_ translationID: String) -> String {
        text[translationID] ?? text["KJV"] ?? ""
    }
}

/// A key word in the original language.
struct WordStudy: Codable, Hashable {
    /// The word in Hebrew or Greek script.
    let original: String
    let transliteration: String
    /// Short gloss, e.g. "to let go, to relax".
    let gloss: LText
    let body: LText
}

/// A verbatim quotation from a Pope, always with its official source.
struct PapalQuote: Codable, Hashable {
    let pope: LText
    /// The quoted words, verbatim from the official English and Spanish texts.
    let text: LText
    /// E.g. "General Audience, 5 October 2011".
    let source: LText
    /// vatican.va page for each language.
    let url: LText
}

struct Blank: Codable, Hashable {
    let prompt: String
    let answer: String
    let options: [String]
}

/// One card in a session. `type` decides which optional fields are present.
struct SessionCard: Codable, Hashable {
    let type: CardKind
    let ref: VerseRef?
    // verse
    let scene: String?
    /// Scripture text keyed by translation id ("KJV", "WEB", "RV1909", later "NIV"...).
    let text: [String: String]?
    let explain: LText?
    let context: LText?
    let apply: LText?
    // choice
    let question: LText?
    let options: [LText]?
    let answer: Int?
    let note: LText?
    // missing word, keyed by translation id
    let blanks: [String: Blank]?
    // order, each piece keyed by translation id
    let pieces: [[String: String]]?
    // crossRef
    let links: [CrossLink]?
    // wordStudy
    let word: WordStudy?
    // papal
    let quote: PapalQuote?

    /// Checks need an answer before the reader can move on.
    var isCheck: Bool { type == .choice || type == .missingWord || type == .order }
    var isStudy: Bool { type == .crossRef || type == .wordStudy || type == .papal }

    func verseText(_ translationID: String) -> String {
        text?[translationID] ?? text?["KJV"] ?? ""
    }
}

struct JourneyDay: Codable, Hashable {
    let day: Int
    let title: LText
    let summary: LText
    /// Index of the verse card offered to save or share at the end.
    let keyCard: Int
    let cards: [SessionCard]
}

struct Journey: Codable, Identifiable, Hashable {
    let id: String
    let asset: String
    let terrain: String
    let seeded: Bool
    let title: LText
    let subtitle: LText
    let books: [String]
    let totalDays: Int
    let days: [JourneyDay]
}

struct Translation: Codable, Identifiable, Hashable {
    let id: String
    let name: String
    let language: String
    /// "publicDomain" today. Licensed translations plug in with another value.
    let license: String
}

struct ContentBundle: Codable {
    let version: Int
    let translations: [Translation]
    let journeys: [Journey]
}

/// A file that only adds Journeys, such as the seasonal `advent.json` (tools/build_advent.py).
struct JourneyBundle: Codable {
    let version: Int
    let journeys: [Journey]
}

/// Loads seeded content from `content.json` (built by tools/build_content.py).
/// A remote or licensed text provider can replace this later without touching views.
final class ContentStore {
    static let shared = ContentStore()

    let bundle: ContentBundle

    private init() {
        if let url = Bundle.main.url(forResource: "content", withExtension: "json"),
           let data = try? Data(contentsOf: url),
           let decoded = try? JSONDecoder().decode(ContentBundle.self, from: data) {
            bundle = decoded
        } else {
            assertionFailure("content.json is missing or malformed")
            bundle = ContentBundle(version: 0, translations: [], journeys: [])
        }
        // Seasonal Journeys come first so they are easy to find while they are in season.
        let seasonal = ContentStore.extraFiles.flatMap { name -> [Journey] in
            guard let url = Bundle.main.url(forResource: name, withExtension: "json"),
                  let data = try? Data(contentsOf: url),
                  let decoded = try? JSONDecoder().decode(JourneyBundle.self, from: data) else {
                assertionFailure("\(name).json is missing or malformed")
                return []
            }
            return decoded.journeys
        }
        journeys = seasonal + bundle.journeys
    }

    /// Extra Journey files shipped next to content.json.
    private static let extraFiles = ["advent"]

    let journeys: [Journey]

    func journey(_ id: String) -> Journey? {
        journeys.first { $0.id == id }
    }

    func translations(for language: AppLanguage) -> [Translation] {
        bundle.translations.filter { $0.language == language.rawValue }
    }

    func translation(_ id: String) -> Translation? {
        bundle.translations.first { $0.id == id }
    }
}

/// The Advent season, used to invite people onto the Advent Journey while it is in season.
enum Advent {
    static let journeyID = "advent"

    /// From the end of November (the earliest First Sunday of Advent is Nov 27) to Christmas Day.
    static func isInSeason(_ date: Date = Date(), calendar: Calendar = .current) -> Bool {
        let c = calendar.dateComponents([.month, .day], from: date)
        guard let month = c.month, let day = c.day else { return false }
        return (month == 11 && day >= 27) || (month == 12 && day <= 25)
    }
}
