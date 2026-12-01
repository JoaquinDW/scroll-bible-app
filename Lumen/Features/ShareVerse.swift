import SwiftUI
import UIKit

// MARK: - What gets shared

/// One verse, ready to become a painted card and a short message for a friend.
struct ShareableVerse: Identifiable, Hashable {
    var reference: String
    var text: String
    var translation: String
    /// Scene the verse was read in. Picked first as the card's background when it has art.
    var scene: String? = nil

    var id: String { "\(reference)|\(translation)" }

    init(reference: String, text: String, translation: String, scene: String? = nil) {
        self.reference = reference
        self.text = text
        self.translation = translation
        self.scene = scene
    }

    init(card: SessionCard, translationID: String, lang: AppLanguage) {
        self.init(reference: card.ref?.display(lang) ?? "",
                  text: card.verseText(translationID),
                  translation: translationID,
                  scene: card.scene)
    }

    init(saved: SavedVerse) {
        self.init(reference: saved.reference, text: saved.text, translation: saved.translationID)
    }

    /// The text that travels with the image (and alone, for "Text only").
    func message(_ lang: AppLanguage) -> String {
        var lines = ["“\(text.trimmingCharacters(in: .whitespacesAndNewlines))”",
                     "— \(reference) (\(translation))"]
        var invite = Copy.shareInvite(lang)
        if let url = Brand.appStoreURL { invite += " \(url.absoluteString)" }
        lines.append("")
        lines.append(invite)
        return lines.joined(separator: "\n")
    }
}

// MARK: - Backgrounds

/// Painted scenes a shared card can sit on. Names match Assets.xcassets;
/// a scene without final art falls back to the layered placeholder.
enum ShareBackground: String, CaseIterable, Identifiable {
    case meadow = "scene_meadow_day_01"
    case path = "scene_meadow_path_01"
    case golden = "scene_meadow_golden_01"
    case dusk = "scene_valley_dusk_01"
    case night = "scene_night_stars_01"

    var id: String { rawValue }

    var label: LText {
        switch self {
        case .meadow: return LText("Meadow", "Prado")
        case .path: return LText("Path", "Sendero")
        case .golden: return LText("Golden hour", "Atardecer dorado")
        case .dusk: return LText("Valley at dusk", "Valle al anochecer")
        case .night: return LText("Starry night", "Noche estrellada")
        }
    }

    /// The scene the verse was read in when it is one of ours, otherwise the meadow.
    static func matching(_ scene: String?) -> ShareBackground {
        guard let scene else { return .meadow }
        return ShareBackground(rawValue: scene) ?? .meadow
    }
}

// MARK: - The card

/// The image a friend receives: a painted scene, the verse on cream paper,
/// the sheep reading in the grass and a small Lumen signature.
/// Laid out at a fixed 360 x 450 pt and rendered at 3x (1080 x 1350, 4:5),
/// which suits chats, Instagram and WhatsApp status alike.
struct VerseShareCard: View {
    var verse: ShareableVerse
    var background: ShareBackground
    var lang: AppLanguage

    static let size = CGSize(width: 360, height: 450)

    private var verseFontSize: CGFloat {
        switch verse.text.count {
        case ..<90: return 23
        case ..<160: return 20
        case ..<260: return 17
        case ..<380: return 15
        default: return 13
        }
    }

    var body: some View {
        ZStack {
            ArtLayer(name: background.rawValue) {
                SceneView(config: SceneConfig.named(background.rawValue, lightLevel: 3))
            }
            .frame(width: Self.size.width, height: Self.size.height)
            .clipped()

            // Soft wash so the paper card reads on any scene.
            LinearGradient(colors: [Brand.Palette.ivory.opacity(0.35), .clear, Brand.Palette.ivory.opacity(0.15)],
                           startPoint: .top, endPoint: .bottom)

            VStack(spacing: 0) {
                Spacer(minLength: 26)
                panel
                    .padding(.horizontal, 26)
                    .rotationEffect(.degrees(-1))
                    .layoutPriority(1)
                Spacer(minLength: 8)
                footer
            }
        }
        .frame(width: Self.size.width, height: Self.size.height)
        .environment(\.dynamicTypeSize, .large)
    }

    private var panel: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(verse.text.trimmingCharacters(in: .whitespacesAndNewlines))
                .font(.system(size: verseFontSize, weight: .medium, design: .serif))
                .foregroundStyle(Brand.Palette.brown)
                .lineSpacing(4)
                .minimumScaleFactor(0.6)
            HStack(alignment: .firstTextBaseline) {
                Text(verse.reference)
                    .font(.system(size: 14, weight: .semibold, design: .serif))
                    .foregroundStyle(Brand.Palette.gold.blended(with: Brand.Palette.brown))
                Spacer(minLength: 8)
                Text(verse.translation)
                    .font(.system(size: 11, weight: .medium, design: .rounded))
                    .foregroundStyle(Brand.Palette.petrolSoft)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(22)
        .background(RoundedRectangle(cornerRadius: 18, style: .continuous).fill(Brand.Palette.paper.opacity(0.96)))
        .overlay(
            RoundedRectangle(cornerRadius: 14, style: .continuous)
                .stroke(Brand.Palette.gold.opacity(0.7), lineWidth: 1.1)
                .padding(6)
        )
        .shadow(color: Brand.Palette.brown.opacity(0.18), radius: 14, y: 7)
    }

    private var footer: some View {
        HStack(alignment: .bottom) {
            SheepView(state: .reading, size: 92)
                .accessibilityHidden(true)
            Spacer()
            VStack(alignment: .trailing, spacing: 2) {
                HStack(spacing: 5) {
                    Image(systemName: "sun.max.fill")
                        .foregroundStyle(Brand.Palette.gold)
                    Text(Brand.name)
                        .font(.system(size: 15, weight: .semibold, design: .serif))
                        .foregroundStyle(Brand.Palette.petrol)
                }
                Text(Copy.shareCardTagline(lang))
                    .font(.system(size: 10, weight: .medium, design: .rounded))
                    .foregroundStyle(Brand.Palette.petrolSoft)
            }
            .padding(.horizontal, 12)
            .padding(.vertical, 7)
            .background(Capsule().fill(Brand.Palette.ivory.opacity(0.9)))
            .padding(.bottom, 14)
        }
        .padding(.horizontal, 16)
        .padding(.bottom, 4)
    }

    /// Renders the card to a 1080 x 1350 image.
    @MainActor
    static func render(_ verse: ShareableVerse, background: ShareBackground, lang: AppLanguage) -> UIImage? {
        let renderer = ImageRenderer(content: VerseShareCard(verse: verse, background: background, lang: lang))
        renderer.proposedSize = ProposedViewSize(size)
        renderer.scale = 3
        renderer.isOpaque = true
        return renderer.uiImage
    }
}

// MARK: - The sheet

/// Preview the card, pick a painted background, and send it to a friend
/// through the system share sheet (Messages, WhatsApp, Instagram...).
struct ShareVerseSheet: View {
    let verse: ShareableVerse

    @Environment(\.lang) private var lang
    @Environment(\.dismiss) private var dismiss
    @State private var background: ShareBackground
    @State private var image: UIImage?

    init(verse: ShareableVerse) {
        self.verse = verse
        _background = State(initialValue: ShareBackground.matching(verse.scene))
    }

    var body: some View {
        VStack(spacing: 18) {
            HStack {
                Text(Copy.shareTitle(lang))
                    .font(Brand.Fonts.title)
                    .foregroundStyle(Brand.Palette.petrol)
                    .accessibilityAddTraits(.isHeader)
                Spacer()
                CloseButton { dismiss() }
            }

            preview
                .frame(maxHeight: .infinity)

            backgroundPicker

            VStack(spacing: 10) {
                if let image {
                    let picture = Image(uiImage: image)
                    ShareLink(item: picture,
                              subject: Text(verse.reference),
                              message: Text(verse.message(lang)),
                              preview: SharePreview(verse.reference, image: picture)) {
                        Label(Copy.shareSend(lang), systemImage: "paperplane.fill")
                    }
                    .buttonStyle(.primary)
                } else {
                    Button {} label: { Label(Copy.shareSend(lang), systemImage: "paperplane.fill") }
                        .buttonStyle(.primary)
                        .disabled(true)
                }
                ShareLink(item: verse.message(lang)) {
                    Label(Copy.shareTextOnly(lang), systemImage: "text.quote")
                }
                .buttonStyle(.quiet)
            }
        }
        .padding(.horizontal, Brand.Metrics.padding)
        .padding(.top, 20)
        .padding(.bottom, 12)
        .background(Brand.Palette.ivory.ignoresSafeArea())
        .onAppear(perform: render)
        .onChange(of: background) { _, _ in render() }
    }

    private var preview: some View {
        Group {
            if let image {
                Image(uiImage: image)
                    .resizable()
                    .aspectRatio(contentMode: .fit)
                    .clipShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
                    .shadow(color: Brand.Palette.brown.opacity(0.16), radius: 14, y: 6)
                    .accessibilityElement()
                    .accessibilityLabel(Text(Copy.a11yShareCard.f(lang, verse.reference)))
                    .accessibilityAddTraits(.isImage)
            } else {
                RoundedRectangle(cornerRadius: 18, style: .continuous)
                    .fill(Brand.Palette.cream)
                    .aspectRatio(VerseShareCard.size.width / VerseShareCard.size.height, contentMode: .fit)
                    .overlay(ProgressView().tint(Brand.Palette.petrol))
            }
        }
    }

    private var backgroundPicker: some View {
        HStack(spacing: 12) {
            ForEach(ShareBackground.allCases) { option in
                let selected = option == background
                Button {
                    withAnimation(.easeInOut(duration: 0.2)) { background = option }
                } label: {
                    ArtLayer(name: option.rawValue) {
                        SceneView(config: SceneConfig.named(option.rawValue))
                    }
                    .frame(width: 48, height: 48)
                    .clipShape(Circle())
                    .overlay(Circle().stroke(selected ? Brand.Palette.gold : Brand.Palette.petrol.opacity(0.15),
                                             lineWidth: selected ? 3 : 1))
                    .padding(3)
                }
                .buttonStyle(.plain)
                .accessibilityLabel(Text(option.label(lang)))
                .accessibilityAddTraits(selected ? [.isButton, .isSelected] : .isButton)
            }
        }
        .frame(maxWidth: .infinity)
    }

    @MainActor
    private func render() {
        image = VerseShareCard.render(verse, background: background, lang: lang)
    }
}

extension View {
    /// Presents the share card sheet whenever `verse` is set.
    func shareVerseSheet(_ verse: Binding<ShareableVerse?>) -> some View {
        modifier(ShareVerseSheetModifier(verse: verse))
    }
}

private struct ShareVerseSheetModifier: ViewModifier {
    @Binding var verse: ShareableVerse?
    @Environment(\.lang) private var lang

    func body(content: Content) -> some View {
        content.sheet(item: $verse) { verse in
            ShareVerseSheet(verse: verse)
                .environment(\.lang, lang)
                .presentationDetents([.large])
                .presentationDragIndicator(.visible)
        }
    }
}
