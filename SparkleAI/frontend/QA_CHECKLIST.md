# Manual QA Checklist

## Admin (`/login` → `/admin/*`)
- [ ] Login with demo creds redirects to `/admin/dashboard`
- [ ] Sidebar nav: Overview, Products, Analytics, Try-on sessions all load
- [ ] Create/edit/delete a product; SKU conflict shows inline error
- [ ] Upload an asset image on a product, confirm it shows
- [ ] Logout returns to `/login`; visiting `/admin/*` while logged out redirects to `/login`

## Storefront homepage (`/`)
- [ ] Hero, category grid, new arrivals, try-on CTA block, gifting banners, trust strip, footer all render
- [ ] "Shop the collection" / category cards navigate correctly

## Collections (`/collections`, `/collections/[category]`)
- [ ] Category filter chips switch collections; "All" clears filter
- [ ] Sort dropdown (Newest/Price/Name) reorders results
- [ ] Search (header search bar) filters by query
- [ ] Empty state shows when a filter/search yields nothing
- [ ] Mobile: filter drawer opens/closes, item count shows

## PDP (`/products/[id]`)
- [ ] Gallery thumbnails switch main image
- [ ] Breadcrumb links work
- [ ] Specs table appears only when asset has real data
- [ ] Add to bag / Save / Try it on all work, with toast feedback
- [ ] Sticky mobile CTA bar appears and works
- [ ] "Complete the look" and "Recently viewed" rails populate after browsing 2+ products

## Wishlist & Cart
- [ ] Heart toggle on card/PDP persists after refresh (localStorage)
- [ ] Cart drawer: quantity +/-, remove, subtotal update correctly
- [ ] Wishlist page empty state + populated state both look right

## Try-on modal
- [ ] "Use live camera" prompts browser permission; on allow, live video shows; on deny, honest fallback message shows
- [ ] "Upload a photo" opens file picker; selected photo displays
- [ ] Reference chip of the product overlays the corner (not real AR fit — labeled as such)
- [ ] End session shows duration + Keep Browsing / Try Again
- [ ] Closing mid-session stops the camera (check browser's camera indicator turns off)

## Analytics-triggering actions (verify in `/admin/analytics` afterward)
- [ ] Viewing a PDP → `product_viewed`
- [ ] Starting a try-on → `tryon_started`; ending → `tryon_ended`
- [ ] Add to bag → `add_to_cart`
